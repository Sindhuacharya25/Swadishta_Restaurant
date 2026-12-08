from rest_framework import serializers
from .models import Order, OrderItem, Bill
from menu.models import MenuItem


class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(
        source='menu_item.name',
        read_only=True
    )
    subtotal = serializers.DecimalField(
        max_digits=8, decimal_places=2,
        read_only=True
    )

    class Meta:
        model = OrderItem
        fields = [
            'id', 'menu_item', 'menu_item_name',
            'quantity', 'price_at_order', 'subtotal'
        ]
        read_only_fields = ['price_at_order', 'subtotal']


class OrderCreateSerializer(serializers.ModelSerializer):
    """Used when customer places an order"""
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'items', 'notes']

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError(
                "Order must have at least one item."
            )
        return items

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        # Create the order first
        order = Order.objects.create(**validated_data)

        for item_data in items_data:
            menu_item = item_data['menu_item']

            # Check item is available
            if not menu_item.is_available:
                raise serializers.ValidationError(
                    f"{menu_item.name} is currently not available."
                )

            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=item_data['quantity'],
                price_at_order=menu_item.price  # freeze price at order time
            )

        return order
    
    def to_representation(self, instance):
        # ← After creation, return full readable response
        return OrderReadSerializer(
            instance,
            context=self.context
        ).data

class OrderReadSerializer(serializers.ModelSerializer):
    """Used when reading/displaying orders"""
    items = OrderItemSerializer(many=True, read_only=True)
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2,
        read_only=True
    )
    customer_name = serializers.CharField(
        source='customer.username',
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'customer_name',
            'items', 'total_price',
            'status', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['customer', 'status', 'created_at', 'updated_at']


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    """Used by staff to update order status only"""
    class Meta:
        model = Order
        fields = ['status']

    def validate_status(self, value):
        current = self.instance.status
        # Define allowed transitions
        allowed = {
            'pending':   ['preparing', 'cancelled'],
            'preparing': ['ready', 'cancelled'],
            'ready':     ['delivered'],
            'delivered': [],
            'cancelled': [],
        }
        if value not in allowed[current]:
            raise serializers.ValidationError(
                f"Cannot change status from '{current}' to '{value}'."
            )
        return value


class BillSerializer(serializers.ModelSerializer):
    grand_total = serializers.DecimalField(
        max_digits=10, decimal_places=2,
        read_only=True
    )
    order_details = OrderReadSerializer(
        source='order',
        read_only=True
    )

    class Meta:
        model = Bill
        fields = [
            'id', 'order', 'order_details',
            'total_amount', 'tax', 'grand_total',
            'status', 'paid_at', 'receipt_sent'
        ]
        read_only_fields = [
            'total_amount', 'grand_total',
            'receipt_sent', 'paid_at'
        ]