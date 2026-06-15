from rest_framework import serializers
from .models import Table, Booking


class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'capacity', 'is_active']


class BookingSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(
        source='customer.username',
        read_only=True
    )
    table_number = serializers.IntegerField(
        source='table.number',
        read_only=True
    )

    class Meta:
        model = Booking
        fields = [
            'id', 'customer', 'customer_name',
            'table', 'table_number',
            'date', 'time_slot', 'guests',
            'status', 'special_requests', 'created_at'
        ]
        read_only_fields = ['customer', 'status', 'created_at']

    def validate(self, attrs):
        # Check if table is already booked for that date + time
        table = attrs['table']
        date = attrs['date']
        time_slot = attrs['time_slot']

        existing = Booking.objects.filter(
            table=table,
            date=date,
            time_slot=time_slot,
            status__in=['pending', 'confirmed']   # ORM lookup
        ).exists()

        if existing:
            raise serializers.ValidationError(
                "This table is already booked for that date and time."
            )

        # Check guest count doesn't exceed table capacity
        if attrs['guests'] > table.capacity:
            raise serializers.ValidationError(
                f"This table fits only {table.capacity} guests."
            )

        return attrs

    def create(self, validated_data):
        # Auto-assign logged-in user as customer
        validated_data['customer'] = self.context['request'].user
        return super().create(validated_data)