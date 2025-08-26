from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db import transaction
from .models import Shop, BusinessCategory

User = get_user_model()


class BusinessCategorySerializer(serializers.ModelSerializer):
    """Serializer for BusinessCategory model"""
    
    class Meta:
        model = BusinessCategory
        fields = ['id', 'name', 'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ShopSerializer(serializers.ModelSerializer):
    """Serializer for Shop model"""
    
    business_category_name = serializers.CharField(source='business_category.name', read_only=True)
    employees_count = serializers.IntegerField(read_only=True)
    current_plan_name = serializers.CharField(source='current_plan.subscription_plan.name', read_only=True)
    subscription_status = serializers.CharField(source='current_plan.status', read_only=True)
    is_subscription_active = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Shop
        fields = [
            'id', 'business_name', 'business_category', 'business_category_name',
            'business_description', 'is_rooms_service', 'is_food_service',
            'tenant_id', 'phone', 'place', 'latitude', 'longitude',
            'is_active', 'employees_count', 'current_plan_name',
            'subscription_status', 'is_subscription_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant_id', 'employees_count', 'business_category_name',
            'current_plan_name', 'subscription_status', 'is_subscription_active',
            'created_at', 'updated_at'
        ]


class ShopCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new shops"""
    
    class Meta:
        model = Shop
        fields = [
            'business_name', 'business_category', 'business_description',
            'is_rooms_service', 'is_food_service', 'phone', 'place',
            'latitude', 'longitude'
        ]
    
    def validate_business_name(self, value):
        """Ensure business name is unique"""
        if Shop.objects.filter(business_name=value).exists():
            raise serializers.ValidationError("A shop with this business name already exists")
        return value


class ShopUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating shop information"""
    
    class Meta:
        model = Shop
        fields = [
            'business_name', 'business_category', 'business_description',
            'is_rooms_service', 'is_food_service', 'phone', 'place',
            'latitude', 'longitude'
        ]
    
    def validate_business_name(self, value):
        """Ensure business name is unique (excluding current shop)"""
        shop_id = self.instance.id if self.instance else None
        if Shop.objects.filter(business_name=value).exclude(id=shop_id).exists():
            raise serializers.ValidationError("A shop with this business name already exists")
        return value


class ShopSummarySerializer(serializers.ModelSerializer):
    """Lightweight serializer for shop summaries"""
    
    business_category_name = serializers.CharField(source='business_category.name', read_only=True)
    
    class Meta:
        model = Shop
        fields = [
            'id', 'business_name', 'business_category_name',
            'tenant_id', 'is_active'
        ]


class ShopOwnerRegistrationSerializer(serializers.Serializer):
    """Serializer for registering a new shop with its owner"""
    
    # Shop fields
    business_name = serializers.CharField(max_length=200)
    business_category = serializers.PrimaryKeyRelatedField(
        queryset=BusinessCategory.objects.filter(is_active=True)
    )
    business_description = serializers.CharField(required=False, allow_blank=True)
    is_rooms_service = serializers.BooleanField(default=False)
    is_food_service = serializers.BooleanField(default=False)
    phone = serializers.CharField(max_length=17, required=False, allow_blank=True)
    place = serializers.CharField(max_length=500, required=False, allow_blank=True)
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6, required=False, allow_null=True)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6, required=False, allow_null=True)
    
    # Owner fields
    owner_username = serializers.CharField(max_length=150)
    owner_email = serializers.EmailField()
    owner_password = serializers.CharField(write_only=True, min_length=8)
    owner_password_confirm = serializers.CharField(write_only=True)
    owner_first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    owner_last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    owner_phone_number = serializers.CharField(max_length=17, required=False, allow_blank=True)
    
    def validate_business_name(self, value):
        """Ensure business name is unique"""
        if Shop.objects.filter(business_name=value).exists():
            raise serializers.ValidationError("A shop with this business name already exists")
        return value
    
    def validate_owner_username(self, value):
        """Ensure username is unique"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists")
        return value
    
    def validate_owner_email(self, value):
        """Ensure email is unique"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists")
        return value
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['owner_password'] != attrs['owner_password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    @transaction.atomic
    def create(self, validated_data):
        """Create shop and owner user in a single transaction"""
        # Extract owner data
        owner_data = {
            'username': validated_data.pop('owner_username'),
            'email': validated_data.pop('owner_email'),
            'first_name': validated_data.pop('owner_first_name', ''),
            'last_name': validated_data.pop('owner_last_name', ''),
            'phone_number': validated_data.pop('owner_phone_number', ''),
            'user_type': 'owner',
        }
        password = validated_data.pop('owner_password')
        validated_data.pop('owner_password_confirm')  # Remove confirmation field
        
        # Create shop first
        shop = Shop.objects.create(**validated_data)
        
        # Create owner user
        owner_data['shop'] = shop
        
        # Generate unique employee_id for this shop
        employee_id = '001'
        counter = 1
        while User.objects.filter(shop=shop, employee_id=employee_id).exists():
            counter += 1
            employee_id = f'{counter:03d}'
        
        owner_data['employee_id'] = employee_id
        
        owner = User.objects.create_user(
            password=password,
            **owner_data
        )
        
        # Create a trial subscription for the new shop
        from subscriptions.models import SubscriptionPlan, SubscriptionTransaction
        from django.utils import timezone
        from datetime import timedelta
        
        try:
            # Get or create a basic trial plan
            trial_plan, created = SubscriptionPlan.objects.get_or_create(
                name='Trial Plan',
                defaults={
                    'plan_type': 'basic',
                    'description': 'Free trial plan for new shops',
                    'price': 0.00,
                    'billing_cycle': 'monthly',
                    'max_employees': 3,
                    'max_tables': 5,
                    'has_analytics': False,
                    'has_api_access': False,
                    'has_multi_location': False,
                    'is_active': True,
                }
            )
            
            # Create trial subscription (30 days)
            trial_subscription = SubscriptionTransaction.objects.create(
                shop=shop,
                subscription_plan=trial_plan,
                start_date=timezone.now(),
                end_date=timezone.now() + timedelta(days=30),
                amount_paid=0.00,
                status='active',
                payment_status='paid',
                payment_method='trial',
                auto_renew=False,
                notes='Automatic trial subscription for new shop registration'
            )
            
            # Set as current plan
            shop.current_plan = trial_subscription
            shop.save()
            
        except Exception as e:
            # Log the error but don't fail the registration
            print(f"Warning: Failed to create trial subscription: {e}")
        
        return {
            'shop': shop,
            'owner': owner
        }
    
    def to_representation(self, instance):
        """Custom representation for the response"""
        shop = instance['shop']
        owner = instance['owner']
        
        from accounts.serializers import UserSerializer
        
        return {
            'shop': ShopSerializer(shop).data,
            'owner': UserSerializer(owner).data,
            'message': 'Shop and owner created successfully'
        }