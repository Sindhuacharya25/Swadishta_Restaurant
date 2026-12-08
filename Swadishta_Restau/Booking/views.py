from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Table, Booking
from .serializers import TableSerializer, BookingSerializer
from users.permissions import IsManager, IsManagerOrStaff


class TableListView(generics.ListCreateAPIView):
    queryset = Table.objects.filter(is_active=True)
    serializer_class = TableSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]    # any logged-in user can see tables
        return [IsManager()]             # only manager can add tables


class BookingListCreateView(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Manager and staff see ALL bookings
        if user.role in ['manager', 'staff']:
            return Booking.objects.select_related(
                'customer', 'table'
            ).all()
        # Customer sees only their own bookings
        return Booking.objects.select_related(
            'customer', 'table'
        ).filter(customer=user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class BookingDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'delete', 'head', 'options']

    def get_queryset(self):
        user = self.request.user
        if user.role in ['manager', 'staff']:
            return Booking.objects.all()
        # Customer can only access their own bookings
        return Booking.objects.filter(customer=user)

    def destroy(self, request, *args, **kwargs):
        booking = self.get_object()
        # Only cancel — never hard delete a booking
        booking.status = 'cancelled'
        booking.save()
        return Response(
            {"message": "Booking cancelled successfully."},
            status=status.HTTP_200_OK
        )
# Create your views here.
