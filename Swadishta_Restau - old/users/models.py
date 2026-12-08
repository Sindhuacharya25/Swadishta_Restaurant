from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    CUSTOMER = 'customer'
    STAFF = 'staff'
    MANAGER = 'manager'

    ROLE_CHOICES = [
        (CUSTOMER, 'Customer'),
        (STAFF, 'Staff'),
        (MANAGER, 'Manager'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=CUSTOMER
    )
    phone = models.CharField(max_length=15, blank=True)

    def is_manager(self):
        return self.role == self.MANAGER

    def is_staff_member(self):
        return self.role == self.STAFF

    def __str__(self):
        return f"{self.username} ({self.role})"

# Create your models here.
