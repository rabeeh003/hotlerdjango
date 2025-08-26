from rest_framework import serializers
from .models import (
    RoomCategory, RoomAmenity, Room, Guest, Booking, LoginSession
)


class RoomAmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomAmenity
        fields = ['id', 'name', 'icon', 'is_active']


class RoomCategorySerializer(serializers.ModelSerializer):
    room_count = serializers.SerializerMethodField()
    
    class Meta:
        model = RoomCategory
        fields = [
            'id', 'shop', 'name', 'description', 'base_price', 
            'max_occupancy', 'room_size', 'bed_type', 'is_active',
            'room_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['shop', 'created_at', 'updated_at']
    
    def get_room_count(self, obj):
        return obj.rooms.filter(is_active=True).count()


class RoomSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    amenities = RoomAmenitySerializer(many=True, read_only=True)
    amenity_ids = serializers.PrimaryKeyRelatedField(
        queryset=RoomAmenity.objects.all(),
        many=True,
        write_only=True,
        source='amenities'
    )
    
    class Meta:
        model = Room
        fields = [
            'id', 'shop', 'category', 'category_name', 'room_number', 
            'floor', 'status', 'amenities', 'amenity_ids', 'current_price',
            'total_bookings', 'total_revenue', 'average_rating',
            'last_cleaned', 'last_maintenance', 'notes', 'is_active',
            'is_available', 'occupancy_rate', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'shop', 'total_bookings', 'total_revenue', 'average_rating',
            'is_available', 'occupancy_rate', 'created_at', 'updated_at'
        ]


class GuestSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    booking_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Guest
        fields = [
            'id', 'shop', 'first_name', 'last_name', 'full_name',
            'email', 'phone', 'id_type', 'id_number', 'address',
            'nationality', 'date_of_birth', 'preferences', 'is_vip',
            'blacklisted', 'booking_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['shop', 'full_name', 'booking_count', 'created_at', 'updated_at']
    
    def get_booking_count(self, obj):
        return obj.bookings.count()


class BookingSerializer(serializers.ModelSerializer):
    guest_name = serializers.CharField(source='guest.full_name', read_only=True)
    room_number = serializers.CharField(source='room.room_number', read_only=True)
    room_category = serializers.CharField(source='room.category.name', read_only=True)
    pending_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    duration_text = serializers.CharField(read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'booking_reference', 'shop', 'room', 
            'room_number', 'room_category', 'guest', 'guest_name',
            'check_in_date', 'check_out_date', 'adults', 'children',
            'actual_check_in', 'actual_check_out', 'room_rate',
            'total_nights', 'subtotal', 'taxes', 'total_amount',
            'advance_amount', 'pending_amount', 'payment_status',
            'status', 'special_requests', 'internal_notes',
            'created_by', 'checked_in_by', 'checked_out_by',
            'duration_text', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'booking_id', 'booking_reference', 'shop', 'total_nights',
            'subtotal', 'total_amount', 'pending_amount', 'duration_text',
            'created_at', 'updated_at'
        ]


class LoginSessionSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    shop_name = serializers.CharField(source='shop.business_name', read_only=True)
    duration_hours = serializers.SerializerMethodField()
    
    class Meta:
        model = LoginSession
        fields = [
            'id', 'user', 'user_name', 'shop', 'shop_name',
            'login_time', 'logout_time', 'total_duration',
            'duration_hours', 'ip_address', 'user_agent',
            'last_activity', 'created_at'
        ]
        read_only_fields = [
            'user_name', 'shop_name', 'duration_hours', 'created_at'
        ]
    
    def get_duration_hours(self, obj):
        if obj.total_duration:
            return round(obj.total_duration.total_seconds() / 3600, 2)
        return None


# Simplified serializers for dropdowns/selections
class RoomCategorySimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomCategory
        fields = ['id', 'name', 'base_price']


class RoomSimpleSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Room
        fields = ['id', 'room_number', 'category_name', 'status', 'current_price']


class GuestSimpleSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = Guest
        fields = ['id', 'full_name', 'phone', 'email']