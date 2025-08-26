from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import SubscriptionPlan, SubscriptionTransaction, NextPlan
from .serializers import (
    SubscriptionPlanSerializer, SubscriptionTransactionSerializer,
    SubscriptionTransactionCreateSerializer, NextPlanSerializer
)


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for SubscriptionPlan - read-only for all users"""
    
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SubscriptionPlan.objects.filter(is_active=True).order_by('price')
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured subscription plans"""
        featured_plans = self.get_queryset().filter(plan_type__in=['standard', 'premium'])
        serializer = self.get_serializer(featured_plans, many=True)
        return Response(serializer.data)


class SubscriptionTransactionViewSet(viewsets.ModelViewSet):
    """ViewSet for SubscriptionTransaction management"""
    
    serializer_class = SubscriptionTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Super users can see all transactions
        if user.is_superuser:
            return SubscriptionTransaction.objects.all().select_related(
                'shop', 'subscription_plan'
            ).order_by('-created_at')
        
        # Users can only see transactions for their shop
        if user.shop:
            return SubscriptionTransaction.objects.filter(
                shop=user.shop
            ).select_related('subscription_plan').order_by('-created_at')
        
        return SubscriptionTransaction.objects.none()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return SubscriptionTransactionCreateSerializer
        return SubscriptionTransactionSerializer
    
    def perform_create(self, serializer):
        # Only owners and superusers can create subscription transactions
        if not (self.request.user.is_superuser or 
                self.request.user.user_type == 'owner'):
            raise permissions.PermissionDenied(
                "Only shop owners can create subscription transactions"
            )
        
        # If not superuser, ensure the shop is the user's shop
        if not self.request.user.is_superuser:
            serializer.validated_data['shop'] = self.request.user.shop
        
        serializer.save()
    
    def perform_update(self, serializer):
        # Only superusers can update transactions (for payment processing)
        if not self.request.user.is_superuser:
            raise permissions.PermissionDenied(
                "Only administrators can update subscription transactions"
            )
        serializer.save()
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active subscription for current user's shop"""
        user = request.user
        if not user.shop:
            return Response({
                'error': 'User is not associated with any shop'
            }, status=status.HTTP_404_NOT_FOUND)
        
        active_subscription = self.get_queryset().filter(
            shop=user.shop,
            status='active'
        ).first()
        
        if not active_subscription:
            return Response({
                'has_active_subscription': False,
                'message': 'No active subscription found'
            })
        
        serializer = self.get_serializer(active_subscription)
        return Response({
            'has_active_subscription': True,
            'subscription': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get subscription history for current user's shop"""
        user = request.user
        if not user.shop:
            return Response({
                'error': 'User is not associated with any shop'
            }, status=status.HTTP_404_NOT_FOUND)
        
        transactions = self.get_queryset().filter(shop=user.shop)
        serializer = self.get_serializer(transactions, many=True)
        
        return Response({
            'transactions': serializer.data,
            'total_count': transactions.count()
        })
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a subscription transaction (admin only)"""
        if not request.user.is_superuser:
            raise permissions.PermissionDenied("Only administrators can activate subscriptions")
        
        transaction = self.get_object()
        
        if transaction.status == 'active':
            return Response({
                'error': 'Subscription is already active'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        transaction.status = 'active'
        transaction.payment_status = 'paid'
        transaction.save()
        
        serializer = self.get_serializer(transaction)
        return Response({
            'message': 'Subscription activated successfully',
            'subscription': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a subscription transaction"""
        transaction = self.get_object()
        
        # Check permissions
        if not (request.user.is_superuser or 
                (request.user.user_type == 'owner' and request.user.shop == transaction.shop)):
            raise permissions.PermissionDenied(
                "You don't have permission to cancel this subscription"
            )
        
        if transaction.status == 'cancelled':
            return Response({
                'error': 'Subscription is already cancelled'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        transaction.status = 'cancelled'
        transaction.save()
        
        serializer = self.get_serializer(transaction)
        return Response({
            'message': 'Subscription cancelled successfully',
            'subscription': serializer.data
        })


class NextPlanViewSet(viewsets.ModelViewSet):
    """ViewSet for NextPlan management"""
    
    serializer_class = NextPlanSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Super users can see all next plans
        if user.is_superuser:
            return NextPlan.objects.all().select_related(
                'shop', 'subscription_transaction__subscription_plan'
            ).order_by('scheduled_start_date')
        
        # Users can only see next plans for their shop
        if user.shop:
            return NextPlan.objects.filter(
                shop=user.shop
            ).select_related(
                'subscription_transaction__subscription_plan'
            ).order_by('scheduled_start_date')
        
        return NextPlan.objects.none()
    
    def perform_create(self, serializer):
        # Only owners and superusers can schedule next plans
        if not (self.request.user.is_superuser or 
                self.request.user.user_type == 'owner'):
            raise permissions.PermissionDenied(
                "Only shop owners can schedule next plans"
            )
        
        # If not superuser, ensure the shop is the user's shop
        if not self.request.user.is_superuser:
            serializer.validated_data['shop'] = self.request.user.shop
        
        serializer.save()