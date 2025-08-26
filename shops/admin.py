from django.contrib import admin
from .models import BusinessCategory, Shop


@admin.register(BusinessCategory)
class BusinessCategoryAdmin(admin.ModelAdmin):
    """Admin configuration for BusinessCategory model"""
    
    list_display = ('name', 'description', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'name': ('name',)}


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    """Admin configuration for Shop model"""
    
    list_display = (
        'business_name', 'business_category', 'is_rooms_service',
        'is_food_service', 'is_active', 'employees_count', 'created_at'
    )
    list_filter = (
        'business_category', 'is_rooms_service', 'is_food_service',
        'is_active', 'created_at'
    )
    search_fields = (
        'business_name', 'business_description', 'place',
        'tenant_id', 'phone'
    )
    readonly_fields = ('tenant_id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Business Information', {
            'fields': (
                'business_name', 'business_category', 'business_description'
            )
        }),
        ('Services', {
            'fields': ('is_rooms_service', 'is_food_service')
        }),
        ('Tenant & Subscription', {
            'fields': ('tenant_id', 'current_plan')
        }),
        ('Location & Contact', {
            'fields': ('phone', 'place', 'latitude', 'longitude')
        }),
        ('Status & Timestamps', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'business_category', 'current_plan'
        ).prefetch_related('employees')
    
    def employees_count(self, obj):
        return obj.employees_count
    employees_count.short_description = 'Employees'
