from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    shop_name = serializers.CharField(source='shop.business_name', read_only=True)
    shop_tenant_id = serializers.CharField(source='shop.tenant_id', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'user_type', 'employee_id', 'phone_number', 'is_active',
            'shop_name', 'shop_tenant_id', 'date_joined', 'last_login'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'shop_name', 'shop_tenant_id']


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users"""
    
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'user_type', 'shop', 'employee_id', 'phone_number',
            'password', 'password_confirm'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def validate_employee_id(self, value):
        """Validate employee_id is unique within the shop"""
        shop = self.initial_data.get('shop')
        if shop and User.objects.filter(shop=shop, employee_id=value).exists():
            raise serializers.ValidationError("Employee ID already exists in this shop")
        return value
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for login requests"""
    
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    employee_id = serializers.CharField(required=False, allow_blank=True)


class RefreshTokenSerializer(serializers.Serializer):
    """Serializer for refresh token requests"""
    
    refresh_token = serializers.CharField()


class LogoutSerializer(serializers.Serializer):
    """Serializer for logout requests"""
    
    refresh_token = serializers.CharField(required=False)