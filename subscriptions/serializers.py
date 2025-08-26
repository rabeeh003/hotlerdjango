from rest_framework import serializers
from .models import SubscriptionPlan, SubscriptionTransaction, NextPlan


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    """Serializer for SubscriptionPlan model"""
    
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id', 'name', 'plan_type', 'description', 'price', 'billing_cycle',
            'max_employees', 'max_tables', 'has_analytics', 'has_api_access',
            'has_multi_location', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SubscriptionTransactionSerializer(serializers.ModelSerializer):
    """Serializer for SubscriptionTransaction model"""
    
    shop_name = serializers.CharField(source='shop.business_name', read_only=True)
    plan_name = serializers.CharField(source='subscription_plan.name', read_only=True)
    plan_type = serializers.CharField(source='subscription_plan.plan_type', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    days_remaining = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = SubscriptionTransaction
        fields = [
            'id', 'shop', 'shop_name', 'subscription_plan', 'plan_name', 'plan_type',
            'start_date', 'end_date', 'amount_paid', 'status', 'payment_status',
            'transaction_id', 'payment_method', 'notes', 'auto_renew',
            'is_active', 'is_expired', 'days_remaining',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'shop_name', 'plan_name', 'plan_type', 'is_active',
            'is_expired', 'days_remaining', 'created_at', 'updated_at'
        ]


class SubscriptionTransactionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating subscription transactions"""
    
    class Meta:
        model = SubscriptionTransaction
        fields = [
            'shop', 'subscription_plan', 'start_date', 'end_date',
            'amount_paid', 'payment_method', 'notes', 'auto_renew'
        ]
    
    def validate(self, attrs):
        """Validate subscription dates"""
        if attrs['start_date'] >= attrs['end_date']:
            raise serializers.ValidationError("End date must be after start date")
        return attrs


class NextPlanSerializer(serializers.ModelSerializer):
    """Serializer for NextPlan model"""
    
    shop_name = serializers.CharField(source='shop.business_name', read_only=True)
    plan_name = serializers.CharField(source='subscription_transaction.subscription_plan.name', read_only=True)
    
    class Meta:
        model = NextPlan
        fields = [
            'id', 'shop', 'shop_name', 'subscription_transaction', 'plan_name',
            'scheduled_start_date', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'shop_name', 'plan_name', 'created_at', 'updated_at']


class SubscriptionSummarySerializer(serializers.ModelSerializer):
    """Lightweight serializer for subscription summaries"""
    
    plan_name = serializers.CharField(source='subscription_plan.name', read_only=True)
    
    class Meta:
        model = SubscriptionTransaction
        fields = [
            'id', 'plan_name', 'status', 'start_date', 'end_date', 'is_active'
        ]