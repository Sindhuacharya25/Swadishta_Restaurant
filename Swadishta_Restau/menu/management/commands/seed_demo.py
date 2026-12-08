from decimal import Decimal
from django.core.management.base import BaseCommand
from users.models import User
from menu.models import Category, MenuItem
from Booking.models import Table


class Command(BaseCommand):
    help = "Seed demo users, categories, menu items, and dining tables for Swadishta"

    def handle(self, *args, **options):
        # 1. Demo accounts
        for username, role, pwd in [
            ("manager_demo", User.MANAGER, "Manager@123"),
            ("staff_demo", User.STAFF, "Staff@123"),
            ("customer_demo", User.CUSTOMER, "Customer@123"),
        ]:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@swadishta.com", "role": role},
            )
            if created:
                user.set_password(pwd)
                if role == User.MANAGER:
                    user.is_staff = True
                    user.is_superuser = True
                user.save()

        # 2. Categories & Dishes
        starters, _ = Category.objects.get_or_create(
            name="Starters", defaults={"description": "Tandoor & crispy appetizers"}
        )
        mains, _ = Category.objects.get_or_create(
            name="Main Course", defaults={"description": "Signature curries & biryanis"}
        )
        beverages, _ = Category.objects.get_or_create(
            name="Beverages", defaults={"description": "Refreshing traditional drinks"}
        )

        dishes = [
            ("Paneer Tikka", "Char-grilled cottage cheese marinated in spiced yogurt", Decimal("240.00"), starters),
            ("Crispy Veg Manchurian", "Indo-Chinese tossed vegetable dumplings", Decimal("190.00"), starters),
            ("Hyderabadi Dum Biryani", "Fragrant basmati rice slow-cooked with aromatic spices", Decimal("290.00"), mains),
            ("Dal Makhani & Butter Naan", "Slow-simmered black lentils served with 2 butter naans", Decimal("260.00"), mains),
            ("Mango Lassi", "Chilled Alphonso mango yogurt smoothie", Decimal("95.00"), beverages),
        ]
        for name, desc, price, cat in dishes:
            MenuItem.objects.get_or_create(
                name=name,
                defaults={"description": desc, "price": price, "category": cat, "is_available": True},
            )

        # 3. Dining Tables
        for num, cap in [(1, 2), (2, 2), (3, 4), (4, 4), (5, 6), (6, 8)]:
            Table.objects.get_or_create(number=num, defaults={"capacity": cap, "is_active": True})

        self.stdout.write(self.style.SUCCESS("Swadishta demo data seeded successfully!"))