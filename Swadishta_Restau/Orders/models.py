from django.db import models
from django.conf import settings
from menu.models import MenuItem

class Order(models.Model):
    PENDING = 'pending'
    PREPARING = 'preparing'
    READY = 'ready'
    DELIVERED = 'delivered'
    CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (PREPARING, 'Preparing'),
        (READY, 'Ready'),
        (DELIVERED, 'Delivered'),
        (CANCELLED, 'Cancelled'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders'
      )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=PENDING
     )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

    def __str__(self):
        return f"Order #{self.id} by {self.customer.username} [{self.status}]"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE,
        related_name='items'
    )
    menu_item = models.ForeignKey(
        MenuItem, on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=1)
    price_at_order = models.DecimalField(
        max_digits=8, decimal_places=2,
       # editable=False  ,
          default=0  # ← hides it from all forms
    )

    def save(self, *args, **kwargs):
        # Auto-copy price from MenuItem when order is placed
        if not self.pk:
            self.price_at_order = self.menu_item.price
        super().save(*args, **kwargs)


    @property
    def subtotal(self):
        return self.quantity * self.price_at_order

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"


class Bill(models.Model):
    UNPAID = 'unpaid'
    PAID = 'paid'

    STATUS_CHOICES = [
        (UNPAID, 'Unpaid'),
        (PAID, 'Paid'),
    ]

    order = models.OneToOneField(
        Order, on_delete=models.CASCADE,
        related_name='bill'
    )
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default=UNPAID
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    receipt_sent = models.BooleanField(default=False)

    @property
    def grand_total(self):
        return self.total_amount + self.tax

    def __str__(self):
        return f"Bill for Order #{self.order.id} - ₹{self.grand_total}"