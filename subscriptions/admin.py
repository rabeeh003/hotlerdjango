from django.contrib import admin
from .models import SubscriptionPlan, SubscriptionTransaction, NextPlan


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    """Admin configuration for SubscriptionPlan model"""
    
    list_display = (
        'name', 'plan_type', 'price', 'billing_cycle',
        'max_employees', 'max_tables', 'is_active'
    )
    list_filter = (
        'plan_type', 'billing_cycle', 'is_active',
        'has_analytics', 'has_api_access', 'has_multi_location'
    )
    search_fields = ('name', 'description')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'plan_type', 'description', 'price', 'billing_cycle')
        }),
        ('Features & Limits', {
            'fields': (
                'max_employees', 'max_tables', 'has_analytics',
                'has_api_access', 'has_multi_location'
            )
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(SubscriptionTransaction)
class SubscriptionTransactionAdmin(admin.ModelAdmin):
    """Admin configuration for SubscriptionTransaction model"""
    
    list_display = (
        'shop', 'subscription_plan', 'status', 'payment_status',
        'start_date', 'end_date', 'amount_paid', 'is_active'
    )
    list_filter = (
        'status', 'payment_status', 'auto_renew',
        'subscription_plan__plan_type', 'created_at'
    )
    search_fields = (
        'shop__business_name', 'subscription_plan__name',
        'transaction_id', 'payment_method'
    )
    readonly_fields = ('created_at', 'updated_at', 'is_active', 'is_expired', 'days_remaining')
    
    fieldsets = (
        ('Subscription Details', {
            'fields': ('shop', 'subscription_plan', 'start_date', 'end_date')
        }),
        ('Payment Information', {
            'fields': (
                'amount_paid', 'payment_status', 'transaction_id',
                'payment_method', 'auto_renew'
            )
        }),
        ('Status', {
            'fields': ('status', 'notes')
        }),
        ('Computed Fields', {
            'fields': ('is_active', 'is_expired', 'days_remaining'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'shop', 'subscription_plan'
        )


@admin.register(NextPlan)
class NextPlanAdmin(admin.ModelAdmin):
    """Admin configuration for NextPlan model"""
    
    list_display = (
        'shop', 'subscription_transaction', 'scheduled_start_date',
        'is_active', 'created_at'
    )
    list_filter = ('is_active', 'scheduled_start_date', 'created_at')
    search_fields = (
        'shop__business_name',
        'subscription_transaction__subscription_plan__name'
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'shop', 'subscription_transaction__subscription_plan'
        )
