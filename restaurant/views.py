from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
# from django_filter.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum, Avg, F
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from .models import (
    FoodCategory, FoodItem, Table, Order, OrderItem, StockMovement
)
from .serializers import (
    FoodCategorySerializer, FoodItemSerializer, TableSerializer,
    OrderSerializer, OrderItemSerializer, StockMovementSerializer,
    FoodCategorySimpleSerializer, FoodItemSimpleSerializer,
    TableSimpleSerializer, OrderSimpleSerializer
)


class FoodCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = FoodCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'display_order', 'created_at']
    ordering = ['display_order', 'name']
    
    def get_queryset(self):
        return FoodCategory.objects.filter(shop=self.request.user.shop)
    
    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)
    
    @action(detail=False, methods=['get'])
    def simple(self, request):
        """Get simplified list for dropdowns"""
        categories = self.get_queryset().filter(is_active=True)
        serializer = FoodCategorySimpleSerializer(categories, many=True)
        return Response(serializer.data)


class FoodItemViewSet(viewsets.ModelViewSet):
    serializer_class = FoodItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = [
    #     'category', 'availability', 'is_vegetarian', 'is_vegan',
    #     'spice_level', 'is_active'
    # ]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'price', 'prep_time', 'created_at']
    ordering = ['category', 'display_order', 'name']
    
    def get_queryset(self):
        return FoodItem.objects.filter(shop=self.request.user.shop).select_related('category')
    
    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available food items for ordering"""
        items = self.get_queryset().filter(
            availability='available',
            is_active=True
        ).exclude(
            Q(daily_limit__isnull=False) & Q(current_stock__lte=0)
        )
        serializer = FoodItemSimpleSerializer(items, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def menu(self, request):
        """Get formatted menu by categories"""
        categories = FoodCategory.objects.filter(
            shop=self.request.user.shop,
            is_active=True
        ).prefetch_related('items')
        
        menu = []
        for category in categories:
            items = category.items.filter(
                is_active=True,
                availability='available'
            ).order_by('display_order', 'name')
            
            if items.exists():
                menu.append({
                    'category': FoodCategorySerializer(category).data,
                    'items': FoodItemSimpleSerializer(items, many=True).data
                })
        
        return Response(menu)
    
    @action(detail=True, methods=['post'])
    def update_stock(self, request, pk=None):
        """Update food item stock"""
        item = self.get_object()
        quantity = request.data.get('quantity', 0)
        movement_type = request.data.get('movement_type', 'adjustment')
        notes = request.data.get('notes', '')
        
        if movement_type not in ['restock', 'adjustment', 'waste']:
            return Response(
                {'error': 'Invalid movement type'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        previous_stock = item.current_stock
        new_stock = max(0, previous_stock + quantity)
        item.current_stock = new_stock
        item.save()
        
        # Create stock movement record
        StockMovement.objects.create(
            food_item=item,
            movement_type=movement_type,
            quantity=quantity,
            previous_stock=previous_stock,
            new_stock=new_stock,
            notes=notes,
            created_by=request.user
        )
        
        return Response({
            'previous_stock': previous_stock,
            'new_stock': new_stock,
            'quantity_changed': quantity
        })
    
    @action(detail=False, methods=['post'])
    def daily_restock(self, request):
        """Restock all items with daily limits"""
        items = self.get_queryset().filter(
            daily_limit__isnull=False,
            is_active=True
        )
        
        restocked_count = 0
        for item in items:
            if item.current_stock < item.daily_limit:
                previous_stock = item.current_stock
                item.current_stock = item.daily_limit
                item.save()
                
                StockMovement.objects.create(
                    food_item=item,
                    movement_type='restock',
                    quantity=item.daily_limit - previous_stock,
                    previous_stock=previous_stock,
                    new_stock=item.daily_limit,
                    notes='Daily restock',
                    created_by=request.user
                )
                restocked_count += 1
        
        return Response({
            'message': f'Restocked {restocked_count} items',
            'restocked_count': restocked_count
        })


class TableViewSet(viewsets.ModelViewSet):
    serializer_class = TableSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['status', 'section', 'is_smoking', 'is_wheelchair_accessible']
    search_fields = ['table_number', 'section']
    ordering_fields = ['table_number', 'capacity', 'created_at']
    ordering = ['table_number']
    
    def get_queryset(self):
        return Table.objects.filter(shop=self.request.user.shop)
    
    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available tables"""
        tables = self.get_queryset().filter(status='available', is_active=True)
        serializer = TableSimpleSerializer(tables, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def status_summary(self, request):
        """Get table status summary"""
        queryset = self.get_queryset()
        summary = queryset.values('status').annotate(count=Count('id')).order_by('status')
        return Response(summary)
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """Change table status"""
        table = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Table.TABLE_STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        table.status = new_status
        table.save()
        
        serializer = self.get_serializer(table)
        return Response(serializer.data)


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['status', 'order_type', 'payment_status', 'table']
    search_fields = [
        'order_number', 'customer_name', 'customer_phone',
        'table__table_number'
    ]
    ordering_fields = ['order_time', 'total_amount', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Different access levels based on user type
        if self.request.user.user_type in ['owner', 'manager']:
            return Order.objects.filter(shop=self.request.user.shop)
        elif self.request.user.user_type in ['food_biller', 'waiter']:
            return Order.objects.filter(shop=self.request.user.shop)
        elif self.request.user.user_type == 'kitchen':
            # Kitchen staff only see orders that need preparation
            return Order.objects.filter(
                shop=self.request.user.shop,
                status__in=['confirmed', 'preparing']
            )
        else:
            return Order.objects.none()
    
    def perform_create(self, serializer):
        serializer.save(
            shop=self.request.user.shop,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active orders (not completed/cancelled)"""
        orders = self.get_queryset().filter(
            status__in=['pending', 'confirmed', 'preparing', 'ready']
        )
        serializer = OrderSimpleSerializer(orders, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def kitchen_queue(self, request):
        """Get orders for kitchen display"""
        orders = self.get_queryset().filter(
            status__in=['confirmed', 'preparing']
        ).select_related('table').prefetch_related('items__food_item')
        
        queue = []
        for order in orders:
            queue.append({
                'id': order.id,
                'order_number': order.order_number,
                'table_number': order.table.table_number if order.table else None,
                'order_type': order.get_order_type_display(),
                'status': order.status,
                'order_time': order.order_time,
                'estimated_time': order.estimated_time,
                'items': [{
                    'id': item.id,
                    'name': item.food_item.name,
                    'quantity': item.quantity,
                    'status': item.status,
                    'special_instructions': item.special_instructions,
                    'prep_time': item.food_item.prep_time,
                } for item in order.items.all()]
            })
        
        return Response(queue)
    
    @action(detail=False, methods=['get'])
    def waiter_orders(self, request):
        """Get orders for specific waiter"""
        if request.user.user_type not in ['waiter', 'owner', 'manager']:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Waiters see orders they created or are serving
        if request.user.user_type == 'waiter':
            orders = self.get_queryset().filter(
                Q(created_by=request.user) | Q(served_by=request.user)
            )
        else:
            # Managers see all orders
            orders = self.get_queryset()
        
        orders = orders.filter(
            status__in=['pending', 'confirmed', 'preparing', 'ready', 'served']
        )
        
        serializer = self.get_serializer(orders, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """Change order status"""
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Order.ORDER_STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = new_status
        
        # Update timestamps based on status
        if new_status == 'ready':
            order.ready_time = timezone.now()
        elif new_status == 'served':
            order.served_time = timezone.now()
            order.served_by = request.user
        
        order.save()
        
        # If order is completed, update table status
        if new_status == 'completed' and order.table:
            order.table.status = 'cleaning'
            order.table.save()
        
        serializer = self.get_serializer(order)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics"""
        today = timezone.now().date()
        queryset = self.get_queryset()
        
        stats = {
            'pending_orders': queryset.filter(status='pending').count(),
            'preparing_orders': queryset.filter(status='preparing').count(),
            'ready_orders': queryset.filter(status='ready').count(),
            'today_orders': queryset.filter(order_time__date=today).count(),
            'today_revenue': queryset.filter(
                order_time__date=today,
                payment_status='paid'
            ).aggregate(
                total=Sum('total_amount')
            )['total'] or 0,
            'avg_prep_time': queryset.filter(
                ready_time__isnull=False,
                order_time__date=today
            ).aggregate(
                avg_time=Avg(
                    F('ready_time') - F('order_time')
                )
            )['avg_time'],
        }
        
        return Response(stats)


class OrderItemViewSet(viewsets.ModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    # filterset_fields = ['status', 'food_item', 'order']
    ordering_fields = ['created_at', 'preparation_start']
    ordering = ['order', 'created_at']
    
    def get_queryset(self):
        return OrderItem.objects.filter(
            order__shop=self.request.user.shop
        ).select_related('order', 'food_item')
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """Change order item status"""
        item = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(OrderItem.ITEM_STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update timestamps based on status
        if new_status == 'preparing' and not item.preparation_start:
            item.preparation_start = timezone.now()
        elif new_status == 'ready' and not item.preparation_end:
            item.preparation_end = timezone.now()
        
        item.status = new_status
        item.save()
        
        # Update stock if item is being prepared
        if new_status == 'preparing' and item.food_item.daily_limit:
            if item.food_item.current_stock >= item.quantity:
                item.food_item.current_stock -= item.quantity
                item.food_item.save()
                
                # Create stock movement
                StockMovement.objects.create(
                    food_item=item.food_item,
                    movement_type='sale',
                    quantity=-item.quantity,
                    previous_stock=item.food_item.current_stock + item.quantity,
                    new_stock=item.food_item.current_stock,
                    reference_order=item.order,
                    created_by=request.user
                )
        
        # Check if all items in order are ready
        if new_status == 'ready':
            order = item.order
            all_ready = not order.items.exclude(status__in=['ready', 'served']).exists()
            if all_ready and order.status == 'preparing':
                order.status = 'ready'
                order.ready_time = timezone.now()
                order.save()
        
        serializer = self.get_serializer(item)
        return Response(serializer.data)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    # filterset_fields = ['movement_type', 'food_item']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return StockMovement.objects.filter(
            food_item__shop=self.request.user.shop
        ).select_related('food_item', 'created_by')
    
    @action(detail=False, methods=['get'])
    def daily_report(self, request):
        """Get daily stock movement report"""
        today = timezone.now().date()
        movements = self.get_queryset().filter(created_at__date=today)
        
        report = {
            'restock': movements.filter(movement_type='restock').aggregate(
                total=Sum('quantity')
            )['total'] or 0,
            'sales': abs(movements.filter(movement_type='sale').aggregate(
                total=Sum('quantity')
            )['total'] or 0),
            'waste': abs(movements.filter(movement_type='waste').aggregate(
                total=Sum('quantity')
            )['total'] or 0),
            'adjustments': movements.filter(movement_type='adjustment').aggregate(
                total=Sum('quantity')
            )['total'] or 0,
        }
        
        return Response(report)