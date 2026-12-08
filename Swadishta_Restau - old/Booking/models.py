from django.db import models
from django.conf import settings

class Table(models.Model):
    number = models.IntegerField(unique=True)
    capacity = models.IntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Table {self.number} (seats {self.capacity})"


class Booking(models.Model):
    PENDING = 'pending'
    CONFIRMED = 'confirmed'
    CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (CONFIRMED, 'Confirmed'),
        (CANCELLED, 'Cancelled'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    table = models.ForeignKey(
        Table, on_delete=models.CASCADE,
        related_name='bookings'
    )
    date = models.DateField()
    time_slot = models.TimeField()
    guests = models.IntegerField()
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    special_requests = models.TextField(blank=True)

    def __str__(self):
        return f"{self.customer.username} | Table {self.table.number} | {self.date}"

    class Meta:
        unique_together = ('table', 'date', 'time_slot')
# Create your models here.
