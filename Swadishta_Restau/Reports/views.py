from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Count
from Orders.models import Order, Bill
from Booking.models import Booking
from users.permissions import IsManager


class DailyReportView(APIView):
    permission_classes = [IsManager]

    def get(self, request):
        today = timezone.now().date()

        # ── Bookings today ──────────────────────────
        bookings_today = Booking.objects.filter(
            date=today
        )
        total_bookings = bookings_today.count()
        confirmed_bookings = bookings_today.filter(
            status='confirmed'
        ).count()
        cancelled_bookings = bookings_today.filter(
            status='cancelled'
        ).count()

        # ── Orders today ────────────────────────────
        orders_today = Order.objects.filter(
            created_at__date=today        # ORM date lookup
        )
        total_orders = orders_today.count()
        orders_by_status = orders_today.values(
            'status'
        ).annotate(count=Count('id'))     # GROUP BY status

        # ── Revenue today ───────────────────────────
        bills_today = Bill.objects.filter(
            order__created_at__date=today  # ORM across FK
        )
        total_revenue = bills_today.filter(
            status='paid'
        ).aggregate(
            revenue=Sum('total_amount')   # SUM query
        )['revenue'] or 0

        total_tax = bills_today.filter(
            status='paid'
        ).aggregate(
            tax=Sum('tax')
        )['tax'] or 0

        total_grand = float(total_revenue) + float(total_tax)

        # ── Bills today ─────────────────────────────
        bills_data = []
        for bill in bills_today.select_related(
            'order__customer'
        ):
            bills_data.append({
                'bill_id': bill.id,
                'order_id': bill.order.id,
                'customer': bill.order.customer.username,
                'total_amount': bill.total_amount,
                'tax': bill.tax,
                'grand_total': bill.grand_total,
                'status': bill.status,
                'paid_at': bill.paid_at,
            })

        # ── Bookings list ───────────────────────────
        bookings_data = []
        for booking in bookings_today.select_related(
            'customer', 'table'
        ):
            bookings_data.append({
                'booking_id': booking.id,
                'customer': booking.customer.username,
                'table': booking.table.number,
                'time_slot': booking.time_slot,
                'guests': booking.guests,
                'status': booking.status,
            })

        return Response({
            'date': today,
            'summary': {
                'total_bookings': total_bookings,
                'confirmed_bookings': confirmed_bookings,
                'cancelled_bookings': cancelled_bookings,
                'total_orders': total_orders,
                'total_revenue': total_revenue,
                'total_tax': total_tax,
                'grand_total_revenue': total_grand,
            },
            'orders_by_status': list(orders_by_status),
            'bills': bills_data,
            'bookings': bookings_data,
        })