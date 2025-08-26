from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for custom User model"""
    
    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'user_type', 'shop', 'employee_id', 'is_active'
    )
    list_filter = (
        'user_type', 'is_active', 'is_staff', 'is_superuser',
        'shop__business_category', 'date_joined'
    )
    search_fields = (
        'username', 'email', 'first_name', 'last_name',
        'employee_id', 'shop__business_name'
    )
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Shop Information', {
            'fields': ('user_type', 'shop', 'employee_id', 'phone_number')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Shop Information', {
            'fields': ('user_type', 'shop', 'employee_id', 'phone_number')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('shop')
