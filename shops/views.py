from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Shop, BusinessCategory
from .serializers import (
    ShopSerializer, ShopCreateSerializer, ShopUpdateSerializer,
    ShopSummarySerializer, BusinessCategorySerializer,
    ShopOwnerRegistrationSerializer
)


class BusinessCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for BusinessCategory - read-only for all users"""
    
    queryset = BusinessCategory.objects.filter(is_active=True)
    serializer_class = BusinessCategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BusinessCategory.objects.filter(is_active=True).order_by('name')


class ShopViewSet(viewsets.ModelViewSet):
    """ViewSet for Shop management with tenant isolation"""
    
    serializer_class = ShopSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Super users can see all shops
        if user.is_superuser:
            return Shop.objects.all().select_related('business_category', 'current_plan')
        
        # Users can only see their own shop
        if user.shop:
            return Shop.objects.filter(tenant_id=user.shop.tenant_id).select_related(
                'business_category', 'current_plan'
            )
        
        return Shop.objects.none()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ShopCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return ShopUpdateSerializer
        elif self.action == 'list':
            return ShopSummarySerializer
        return ShopSerializer
    
    def perform_create(self, serializer):
        # Only superusers can create shops
        if not self.request.user.is_superuser:
            raise permissions.PermissionDenied("Only administrators can create shops")
        serializer.save()
    
    def perform_update(self, serializer):
        # Only owners and managers can update shop details
        if self.request.user.user_type not in ['owner', 'manager']:
            raise permissions.PermissionDenied("Only owners and managers can update shop details")
        serializer.save()
    
    def perform_destroy(self, instance):
        # Only superusers can delete shops
        if not self.request.user.is_superuser:
            raise permissions.PermissionDenied("Only administrators can delete shops")
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def my_shop(self, request):
        """Get current user's shop details"""
        user = request.user
        if not user.shop:
            return Response({
                'error': 'User is not associated with any shop'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = self.get_serializer(user.shop)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def employees(self, request, pk=None):
        """Get employees of a specific shop"""
        shop = self.get_object()
        
        # Check if user has permission to view employees
        if request.user.user_type not in ['owner', 'manager'] and request.user.shop != shop:
            raise permissions.PermissionDenied("You don't have permission to view employees")
        
        from accounts.serializers import UserSerializer
        employees = shop.employees.all().order_by('user_type', 'username')
        serializer = UserSerializer(employees, many=True)
        
        return Response({
            'employees': serializer.data,
            'total_count': employees.count()
        })
    
    @action(detail=True, methods=['get'])
    def subscription_status(self, request, pk=None):
        """Get subscription status for a shop"""
        shop = self.get_object()
        
        if not shop.current_plan:
            return Response({
                'has_subscription': False,
                'message': 'No active subscription'
            })
        
        from subscriptions.serializers import SubscriptionSummarySerializer
        serializer = SubscriptionSummarySerializer(shop.current_plan)
        
        return Response({
            'has_subscription': True,
            'subscription': serializer.data,
            'is_active': shop.is_subscription_active,
            'days_remaining': shop.current_plan.days_remaining
        })
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        """Register a new shop with its owner (public endpoint)"""
        serializer = ShopOwnerRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                result = serializer.save()
                return Response(
                    serializer.to_representation(result),
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                return Response({
                    'error': 'Failed to create shop and owner',
                    'details': str(e)
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)