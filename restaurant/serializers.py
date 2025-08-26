from rest_framework import serializers
from .models import (
    FoodCategory, FoodItem, Table, Order, OrderItem, StockMovement
)


class FoodCategorySerializer(serializers.ModelSerializer):
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = FoodCategory
        fields = [
            'id', 'shop', 'name', 'description', 'display_order',
            'is_active', 'item_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['shop', 'item_count', 'created_at', 'updated_at']
    
    def get_item_count(self, obj):
        return obj.items.filter(is_active=True).count()


class FoodItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_available = serializers.BooleanField(read_only=True)
    profit_margin = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    class Meta:
        model = FoodItem
        fields = [
            'id', 'shop', 'category', 'category_name', 'name', 'description',
            'price', 'cost_price', 'availability', 'daily_limit', 'current_stock',
            'spice_level', 'prep_time', 'is_vegetarian', 'is_vegan', 'is_gluten_free',
            'calories', 'display_order', 'image', 'total_orders', 'total_revenue',
            'average_rating', 'is_available', 'profit_margin', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'shop', 'total_orders', 'total_revenue', 'average_rating',
            'is_available', 'profit_margin', 'created_at', 'updated_at'
        ]


class TableSerializer(serializers.ModelSerializer):
    is_available = serializers.BooleanField(read_only=True)
    current_order = serializers.SerializerMethodField()
    
    class Meta:
        model = Table
        fields = [
            'id', 'shop', 'table_number', 'capacity', 'status', 'section',
            'is_smoking', 'is_wheelchair_accessible', 'has_power_outlet',
            'notes', 'is_available', 'current_order', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'shop', 'is_available', 'current_order', 'created_at', 'updated_at'
        ]
    
    def get_current_order(self, obj):
        # Get the most recent active order for this table
        current_order = obj.orders.filter(
            status__in=['pending', 'confirmed', 'preparing', 'ready']
        ).first()
        if current_order:
            return {
                'id': current_order.id,
                'order_number': current_order.order_number,
                'status': current_order.status,
                'total_amount': current_order.total_amount
            }
        return None


class OrderItemSerializer(serializers.ModelSerializer):
    food_item_name = serializers.CharField(source='food_item.name', read_only=True)
    food_item_category = serializers.CharField(source='food_item.category.name', read_only=True)
    preparation_time = serializers.DurationField(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'order', 'food_item', 'food_item_name', 'food_item_category',
            'quantity', 'unit_price', 'total_price', 'status',
            'preparation_start', 'preparation_end', 'preparation_time',
            'special_instructions', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'total_price', 'preparation_time', 'created_at', 'updated_at'
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    table_number = serializers.CharField(source='table.table_number', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    served_by_name = serializers.CharField(source='served_by.get_full_name', read_only=True)
    pending_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_id', 'order_number', 'shop', 'table', 'table_number',
            'customer_name', 'customer_phone', 'customer_address',
            'order_type', 'status', 'subtotal', 'tax_amount', 'discount_amount',
            'total_amount', 'payment_status', 'pending_amount',
            'created_by', 'created_by_name', 'served_by', 'served_by_name',
            'special_instructions', 'estimated_time', 'order_time',
            'ready_time', 'served_time', 'items', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'order_id', 'order_number', 'shop', 'pending_amount',
            'created_at', 'updated_at'
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    food_item_name = serializers.CharField(source='food_item.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'food_item', 'food_item_name', 'movement_type',
            'quantity', 'previous_stock', 'new_stock', 'reference_order',
            'notes', 'created_by', 'created_by_name', 'created_at'
        ]
        read_only_fields = [
            'food_item_name', 'new_stock', 'created_by_name', 'created_at'
        ]


# Simplified serializers for dropdowns/selections
class FoodCategorySimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ['id', 'name', 'display_order']


class FoodItemSimpleSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_available = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = FoodItem
        fields = [
            'id', 'name', 'category_name', 'price', 'availability',
            'current_stock', 'is_available', 'prep_time'
        ]


class TableSimpleSerializer(serializers.ModelSerializer):
    is_available = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Table
        fields = ['id', 'table_number', 'capacity', 'status', 'is_available']


class OrderSimpleSerializer(serializers.ModelSerializer):
    table_number = serializers.CharField(source='table.table_number', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'table_number', 'customer_name',
            'order_type', 'status', 'total_amount', 'order_time'
        ]