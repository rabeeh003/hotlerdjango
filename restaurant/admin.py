from django.contrib import admin
from .models import (
    FoodCategory, FoodItem, Table, Order, OrderItem, StockMovement
)


@admin.register(FoodCategory)
class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'shop', 'display_order', 'is_active']
    list_filter = ['shop', 'is_active']
    search_fields = ['name', 'shop__business_name']
    ordering = ['shop', 'display_order', 'name']


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'category', 'price', 'availability', 'current_stock', 
        'daily_limit', 'is_active'
    ]
    list_filter = [
        'shop', 'category', 'availability', 'is_vegetarian', 
        'is_vegan', 'spice_level', 'is_active'
    ]
    search_fields = ['name', 'shop__business_name']
    ordering = ['shop', 'category', 'display_order', 'name']
    readonly_fields = ['total_orders', 'total_revenue', 'is_available', 'profit_margin']


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['table_number', 'shop', 'capacity', 'status', 'section', 'is_active']
    list_filter = ['shop', 'status', 'section', 'is_smoking', 'is_wheelchair_accessible']
    search_fields = ['table_number', 'shop__business_name']
    ordering = ['shop', 'table_number']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'customer_name', 'table', 'order_type', 
        'status', 'total_amount', 'payment_status', 'order_time'
    ]
    list_filter = [
        'shop', 'order_type', 'status', 'payment_status', 'order_time'
    ]
    search_fields = [
        'order_number', 'customer_name', 'customer_phone', 
        'table__table_number'
    ]
    date_hierarchy = 'order_time'
    ordering = ['-created_at']
    readonly_fields = ['order_id', 'pending_amount']
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # If editing existing order
            return self.readonly_fields + ['order_number']
        return self.readonly_fields


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total_price', 'preparation_time']


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'food_item', 'quantity', 'unit_price', 
        'total_price', 'status'
    ]
    list_filter = ['status', 'order__shop', 'food_item__category']
    search_fields = [
        'order__order_number', 'food_item__name'
    ]
    ordering = ['-created_at']
    readonly_fields = ['total_price', 'preparation_time']


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = [
        'food_item', 'movement_type', 'quantity', 'previous_stock', 
        'new_stock', 'created_at'
    ]
    list_filter = ['movement_type', 'food_item__shop', 'created_at']
    search_fields = ['food_item__name', 'notes']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    readonly_fields = ['new_stock']


# Add OrderItems as inline to Order admin
OrderAdmin.inlines = [OrderItemInline]