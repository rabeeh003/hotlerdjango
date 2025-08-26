from django.contrib import admin
from .models import RoomCategory, RoomAmenity, Room, Guest, Booking, LoginSession


@admin.register(RoomCategory)
class RoomCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'shop', 'base_price', 'max_occupancy', 'is_active']
    list_filter = ['shop', 'is_active', 'bed_type']
    search_fields = ['name', 'shop__business_name']
    ordering = ['shop', 'base_price']


@admin.register(RoomAmenity)
class RoomAmenityAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'shop', 'category', 'status', 'current_price', 'is_active']
    list_filter = ['shop', 'category', 'status', 'is_active']
    search_fields = ['room_number', 'shop__business_name']
    filter_horizontal = ['amenities']
    ordering = ['shop', 'room_number']


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'shop', 'phone', 'email', 'is_vip', 'blacklisted']
    list_filter = ['shop', 'is_vip', 'blacklisted', 'nationality']
    search_fields = ['first_name', 'last_name', 'phone', 'email']
    ordering = ['last_name', 'first_name']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'booking_reference', 'guest', 'room', 'check_in_date', 
        'check_out_date', 'status', 'payment_status', 'total_amount'
    ]
    list_filter = [
        'shop', 'status', 'payment_status', 'check_in_date', 'check_out_date'
    ]
    search_fields = [
        'booking_reference', 'guest__first_name', 'guest__last_name',
        'room__room_number'
    ]
    date_hierarchy = 'check_in_date'
    ordering = ['-created_at']
    readonly_fields = ['booking_id', 'total_nights', 'subtotal', 'pending_amount']


@admin.register(LoginSession)
class LoginSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'shop', 'login_time', 'logout_time', 'total_duration']
    list_filter = ['shop', 'login_time']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    date_hierarchy = 'login_time'
    ordering = ['-login_time']
    readonly_fields = ['total_duration']