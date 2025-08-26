from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from .models import User
from .serializers import UserSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    Custom login view that supports both username+password and employee_id+username+password
    Returns JWT tokens with shop tenant information
    """
    username = request.data.get('username')
    password = request.data.get('password')
    employee_id = request.data.get('employee_id')  # Optional for employee login
    
    if not username or not password:
        return Response({
            'error': 'Username and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Try to authenticate user
    user = authenticate(username=username, password=password)
    
    if user is None:
        return Response({
            'error': 'Invalid credentials'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    if not user.is_active:
        return Response({
            'error': 'User account is disabled'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # If employee_id is provided, verify it matches the user's employee_id
    if employee_id and user.employee_id != employee_id:
        return Response({
            'error': 'Invalid employee ID'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Check if user has a shop (for tenant validation)
    if not user.shop:
        return Response({
            'error': 'User is not associated with any shop'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if shop is active
    if not user.shop.is_active:
        return Response({
            'error': 'Shop is currently inactive'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Check if shop has an active subscription
    if not user.shop.is_subscription_active:
        return Response({
            'error': 'Shop subscription has expired or is inactive'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Generate JWT tokens
    refresh = RefreshToken.for_user(user)
    access_token = refresh.access_token
    
    # Add custom claims to the token
    access_token['shop_tenant_id'] = str(user.shop.tenant_id)
    access_token['user_type'] = user.user_type
    access_token['shop_id'] = user.shop.id
    access_token['employee_id'] = user.employee_id
    
    # Update last login
    update_last_login(None, user)
    
    # Serialize user data
    user_serializer = UserSerializer(user)
    
    return Response({
        'message': 'Login successful',
        'access_token': str(access_token),
        'refresh_token': str(refresh),
        'user': user_serializer.data,
        'shop': {
            'id': user.shop.id,
            'tenant_id': str(user.shop.tenant_id),
            'business_name': user.shop.business_name,
            'business_category': user.shop.business_category.name,
            'is_rooms_service': user.shop.is_rooms_service,
            'is_food_service': user.shop.is_food_service,
        }
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token_view(request):
    """
    Refresh JWT token while maintaining shop tenant information
    """
    refresh_token = request.data.get('refresh_token')
    
    if not refresh_token:
        return Response({
            'error': 'Refresh token is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        refresh = RefreshToken(refresh_token)
        user = User.objects.get(id=refresh['user_id'])
        
        # Check if user and shop are still active
        if not user.is_active:
            return Response({
                'error': 'User account is disabled'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.shop or not user.shop.is_active:
            return Response({
                'error': 'Shop is inactive'
            }, status=status.HTTP_403_FORBIDDEN)
        
        if not user.shop.is_subscription_active:
            return Response({
                'error': 'Shop subscription has expired'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Generate new access token
        access_token = refresh.access_token
        
        # Add custom claims
        access_token['shop_tenant_id'] = str(user.shop.tenant_id)
        access_token['user_type'] = user.user_type
        access_token['shop_id'] = user.shop.id
        access_token['employee_id'] = user.employee_id
        
        return Response({
            'access_token': str(access_token)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Invalid refresh token'
        }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
def profile_view(request):
    """
    Get current user profile with shop information
    """
    user = request.user
    serializer = UserSerializer(user)
    
    return Response({
        'user': serializer.data,
        'shop': {
            'id': user.shop.id,
            'tenant_id': str(user.shop.tenant_id),
            'business_name': user.shop.business_name,
            'business_category': user.shop.business_category.name,
            'is_rooms_service': user.shop.is_rooms_service,
            'is_food_service': user.shop.is_food_service,
        } if user.shop else None
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
def logout_view(request):
    """
    Logout user by blacklisting the refresh token
    """
    try:
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        
        return Response({
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)