from django.contrib import admin
from .models import Order, OrderItem, Bill

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 3                        # shows 3 empty rows by default
    fields = ['menu_item', 'quantity', 'price_at_order']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'status', 'total_price', 'created_at']
    list_filter = ['status']
    inlines = [OrderItemInline]      # ← items appear inside order form

@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ['order', 'total_amount', 'tax', 'status', 'receipt_sent']
