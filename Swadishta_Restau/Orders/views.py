from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Order, Bill
from .serializers import (
    OrderCreateSerializer,
    OrderReadSerializer,
    OrderStatusUpdateSerializer,
    BillSerializer,
)
from users.permissions import IsManager, IsManagerOrStaff
from .email_utils import send_receipt_email  

class OrderListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderReadSerializer

    def get_queryset(self):
        user = self.request.user
        # Staff and manager see all orders
        if user.role in ['manager', 'staff']:
            return Order.objects.prefetch_related(
                'items__menu_item'
            ).all().order_by('-created_at')
        # Customer sees only their orders
        return Order.objects.prefetch_related(
            'items__menu_item'
        ).filter(customer=user).order_by('-created_at')

    def perform_create(self, serializer):
        # Auto-assign logged-in user as customer
        serializer.save(customer=self.request.user)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderReadSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['manager', 'staff']:
            return Order.objects.prefetch_related('items__menu_item').all()
        return Order.objects.prefetch_related(
            'items__menu_item'
        ).filter(customer=user)


class OrderStatusUpdateView(generics.UpdateAPIView):
    """Staff/Manager can update order status"""
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [IsManagerOrStaff]
    queryset = Order.objects.all()
    http_method_names = ['patch']       # only PATCH allowed, not PUT


class BillCreateView(APIView):
    """Manager generates bill for a delivered order"""
    permission_classes = [IsManager]

    def post(self, request, order_id):
        try:
            order = Order.objects.prefetch_related(
                'items'
            ).get(id=order_id)
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Can only bill a delivered order
        if order.status != 'delivered':
            return Response(
                {"error": "Can only generate bill for delivered orders."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check bill doesn't already exist
        if hasattr(order, 'bill'):
            return Response(
                {"error": "Bill already exists for this order."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Calculate totals
        total = order.total_price
        tax = round(total * 18 / 100, 2)   # 18% GST

        bill = Bill.objects.create(
            order=order,
            total_amount=total,
            tax=tax,
            status='unpaid'
        )

        serializer = BillSerializer(bill)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class BillDetailView(generics.RetrieveUpdateAPIView):
    """View and update bill (mark as paid)"""
    serializer_class = BillSerializer
    #lookup_field = 'order_id'           # ← add this line
    #lookup_url_kwarg = 'order_id'       # ← add this line

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsManager()]            # only manager marks as paid

    def get_queryset(self):
        user = self.request.user
        if user.role in ['manager', 'staff']:
            return Bill.objects.select_related('order').all()
        # Customer can only see their own bill
        return Bill.objects.select_related(
            'order'
        ).filter(order__customer=user)   # ORM lookup across FK

    def perform_update(self, serializer):
        if serializer.validated_data.get('status') == 'paid':
            bill = serializer.save(paid_at=timezone.now())
            # Send receipt email automatically
            send_receipt_email(bill)
        else:
            serializer.save()
# Create your views here.
