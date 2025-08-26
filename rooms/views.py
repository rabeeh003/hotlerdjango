from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
# from django_filter.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum, Avg
from django.utils import timezone
from datetime import datetime, timedelta

from .models import (
    RoomCategory, RoomAmenity, Room, Guest, Booking, LoginSession
)
from .serializers import (
    RoomCategorySerializer, RoomAmenitySerializer, RoomSerializer,
    GuestSerializer, BookingSerializer, LoginSessionSerializer,
    RoomCategorySimpleSerializer, RoomSimpleSerializer, GuestSimpleSerializer
)


class RoomCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = RoomCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['is_active', 'bed_type']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'base_price', 'created_at']
    ordering = ['display_order', 'name']
    
    def get_queryset(self):
        return RoomCategory.objects.filter(shop=self.request.user.shop)
    
    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)
    
    @action(detail=False, methods=['get'])
    def simple(self, request):
        """Get simplified list for dropdowns"""
        categories = self.get_queryset().filter(is_active=True)
        serializer = RoomCategorySimpleSerializer(categories, many=True)
        return Response(serializer.data)


class RoomAmenityViewSet(viewsets.ModelViewSet):
    queryset = RoomAmenity.objects.all()
    serializer_class = RoomAmenitySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    # filterset_fields = ['is_active']
    search_fields = ['name']
    ordering = ['name']


class RoomViewSet(viewsets.ModelViewSet):
    serializer_class = RoomSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['category', 'status', 'floor', 'is_active']
    search_fields = ['room_number', 'category__name']
    ordering_fields = ['room_number', 'current_price', 'created_at']
    ordering = ['room_number']
    
    def get_queryset(self):
        return Room.objects.filter(shop=self.request.user.shop).select_related('category')
    
    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available rooms"""
        rooms = self.get_queryset().filter(status='available', is_active=True)
        serializer = RoomSimpleSerializer(rooms, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def status_summary(self, request):
        """Get room status summary"""
        queryset = self.get_queryset()
        summary = queryset.values('status').annotate(count=Count('id')).order_by('status')
        return Response(summary)
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """Change room status"""
        room = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Room.ROOM_STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        room.status = new_status
        room.save()
        
        serializer = self.get_serializer(room)
        return Response(serializer.data)


class GuestViewSet(viewsets.ModelViewSet):
    serializer_class = GuestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['is_vip', 'blacklisted', 'nationality']
    search_fields = ['first_name', 'last_name', 'phone', 'email', 'id_number']
    ordering_fields = ['first_name', 'last_name', 'created_at']
    ordering = ['last_name', 'first_name']
    
    def get_queryset(self):
        return Guest.objects.filter(shop=self.request.user.shop)
    
    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)
    
    @action(detail=False, methods=['get'])
    def simple(self, request):
        """Get simplified guest list for dropdowns"""
        guests = self.get_queryset().filter(blacklisted=False)
        serializer = GuestSimpleSerializer(guests, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def booking_history(self, request, pk=None):
        """Get guest's booking history"""
        guest = self.get_object()
        bookings = guest.bookings.all()[:10]  # Last 10 bookings
        from .serializers import BookingSerializer
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # filterset_fields = ['status', 'payment_status', 'room', 'guest']
    search_fields = [
        'booking_reference', 'guest__first_name', 'guest__last_name',
        'guest__phone', 'room__room_number'
    ]
    ordering_fields = ['check_in_date', 'check_out_date', 'created_at', 'total_amount']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Booking.objects.filter(shop=self.request.user.shop).select_related(
            'room', 'guest', 'room__category'
        )
    
    def perform_create(self, serializer):
        serializer.save(
            shop=self.request.user.shop,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def today_arrivals(self, request):
        """Get today's check-in bookings"""
        today = timezone.now().date()
        bookings = self.get_queryset().filter(
            check_in_date=today,
            status__in=['pending', 'confirmed']
        )
        serializer = self.get_serializer(bookings, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def today_departures(self, request):
        """Get today's check-out bookings"""
        today = timezone.now().date()
        bookings = self.get_queryset().filter(
            check_out_date=today,
            status='checked_in'
        )
        serializer = self.get_serializer(bookings, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def check_in(self, request, pk=None):
        """Check in a guest"""
        booking = self.get_object()
        
        if booking.status != 'pending':
            return Response(
                {'error': 'Booking is not in pending status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'checked_in'
        booking.actual_check_in = timezone.now()
        booking.checked_in_by = request.user
        booking.save()
        
        # Update room status
        booking.room.status = 'occupied'
        booking.room.save()
        
        serializer = self.get_serializer(booking)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def check_out(self, request, pk=None):
        """Check out a guest"""
        booking = self.get_object()
        
        if booking.status != 'checked_in':
            return Response(
                {'error': 'Booking is not in checked-in status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'checked_out'
        booking.actual_check_out = timezone.now()
        booking.checked_out_by = request.user
        booking.save()
        
        # Update room status
        booking.room.status = 'cleaning'  # Room needs cleaning after checkout
        booking.room.save()
        
        serializer = self.get_serializer(booking)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics"""
        today = timezone.now().date()
        queryset = self.get_queryset()
        
        stats = {
            'pending_checkin': queryset.filter(
                check_in_date=today, status='pending'
            ).count(),
            'checked_in': queryset.filter(status='checked_in').count(),
            'pending_checkout': queryset.filter(
                check_out_date=today, status='checked_in'
            ).count(),
            'today_revenue': queryset.filter(
                check_in_date=today
            ).aggregate(
                total=Sum('total_amount')
            )['total'] or 0,
            'occupancy_rate': self._calculate_occupancy_rate(),
        }
        
        return Response(stats)
    
    def _calculate_occupancy_rate(self):
        """Calculate current occupancy rate"""
        total_rooms = Room.objects.filter(
            shop=self.request.user.shop, is_active=True
        ).count()
        
        if total_rooms == 0:
            return 0
        
        occupied_rooms = Room.objects.filter(
            shop=self.request.user.shop,
            status='occupied'
        ).count()
        
        return round((occupied_rooms / total_rooms) * 100, 1)


class LoginSessionViewSet(viewsets.ModelViewSet):
    serializer_class = LoginSessionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    # filterset_fields = ['user', 'shop']
    ordering_fields = ['login_time', 'logout_time']
    ordering = ['-login_time']
    
    def get_queryset(self):
        # Users can only see their own sessions or managers can see all
        if self.request.user.user_type in ['owner', 'manager']:
            return LoginSession.objects.filter(shop=self.request.user.shop)
        else:
            return LoginSession.objects.filter(
                user=self.request.user,
                shop=self.request.user.shop
            )
    
    @action(detail=False, methods=['get'])
    def my_sessions(self, request):
        """Get current user's login sessions"""
        sessions = LoginSession.objects.filter(
            user=request.user,
            shop=request.user.shop
        ).order_by('-login_time')[:30]  # Last 30 sessions
        
        serializer = self.get_serializer(sessions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def daily_report(self, request):
        """Get daily login report for managers"""
        if request.user.user_type not in ['owner', 'manager']:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        today = timezone.now().date()
        sessions = self.get_queryset().filter(
            login_time__date=today
        ).select_related('user')
        
        report = []
        for session in sessions:
            report.append({
                'user': session.user.get_full_name(),
                'user_type': session.user.get_user_type_display(),
                'login_time': session.login_time,
                'logout_time': session.logout_time,
                'duration': session.total_duration,
            })
        
        return Response(report)