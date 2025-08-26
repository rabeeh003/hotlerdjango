from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class RoomCategory(models.Model):
    """Model for room categories (Standard, Deluxe, Suite, etc.)"""
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='room_categories'
    )
    
    name = models.CharField(
        max_length=100,
        help_text="e.g., Standard, Deluxe, Suite, Executive"
    )
    
    description = models.TextField(blank=True, null=True)
    
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Base price per night"
    )
    
    max_occupancy = models.PositiveIntegerField(
        default=2,
        help_text="Maximum number of guests"
    )
    
    # Room features
    room_size = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Room size in square feet"
    )
    
    bed_type = models.CharField(
        max_length=50,
        choices=[
            ('single', 'Single Bed'),
            ('double', 'Double Bed'),
            ('queen', 'Queen Bed'),
            ('king', 'King Bed'),
            ('twin', 'Twin Beds'),
            ('bunk', 'Bunk Beds'),
        ],
        default='double'
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['shop', 'name']
        ordering = ['shop', 'base_price']
    
    def __str__(self):
        return f"{self.shop.business_name} - {self.name}"


class RoomAmenity(models.Model):
    """Model for room amenities"""
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="e.g., WiFi, AC, TV, Mini Bar, Balcony"
    )
    
    icon = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Icon class for UI display"
    )
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Room(models.Model):
    """Model for individual rooms"""
    
    ROOM_STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Under Maintenance'),
        ('cleaning', 'Being Cleaned'),
        ('reserved', 'Reserved'),
        ('out_of_order', 'Out of Order'),
    ]
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='rooms'
    )
    
    category = models.ForeignKey(
        RoomCategory,
        on_delete=models.CASCADE,
        related_name='rooms'
    )
    
    room_number = models.CharField(
        max_length=20,
        help_text="Room number or identifier"
    )
    
    floor = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Floor number"
    )
    
    status = models.CharField(
        max_length=20,
        choices=ROOM_STATUS_CHOICES,
        default='available'
    )
    
    amenities = models.ManyToManyField(
        RoomAmenity,
        blank=True,
        related_name='rooms'
    )
    
    # Pricing
    current_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Current price per night (can override category base price)"
    )
    
    # Statistics
    total_bookings = models.PositiveIntegerField(default=0)
    total_revenue = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    
    # Housekeeping
    last_cleaned = models.DateTimeField(null=True, blank=True)
    last_maintenance = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Special notes about this room"
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['shop', 'room_number']
        ordering = ['shop', 'room_number']
    
    def __str__(self):
        return f"Room {self.room_number} - {self.category.name}"
    
    @property
    def is_available(self):
        """Check if room is available for booking"""
        return self.status == 'available'
    
    @property
    def occupancy_rate(self):
        """Calculate occupancy rate percentage"""
        if self.total_bookings == 0:
            return 0
        # This would need more complex calculation based on actual booking dates
        return min(85, self.total_bookings * 10)  # Simplified calculation


class Guest(models.Model):
    """Model for guest information"""
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='guests'
    )
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20)
    
    # Identity information
    id_type = models.CharField(
        max_length=50,
        choices=[
            ('passport', 'Passport'),
            ('driving_license', 'Driving License'),
            ('national_id', 'National ID'),
            ('voter_id', 'Voter ID'),
            ('other', 'Other'),
        ],
        blank=True,
        null=True
    )
    
    id_number = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )
    
    address = models.TextField(blank=True, null=True)
    nationality = models.CharField(max_length=100, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    
    # Guest preferences
    preferences = models.TextField(
        blank=True,
        null=True,
        help_text="Special preferences or notes"
    )
    
    is_vip = models.BooleanField(default=False)
    blacklisted = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Booking(models.Model):
    """Model for room bookings"""
    
    BOOKING_STATUS_CHOICES = [
        ('pending', 'Pending Confirmation'),
        ('confirmed', 'Confirmed'),
        ('checked_in', 'Checked In'),
        ('checked_out', 'Checked Out'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Payment Pending'),
        ('partial', 'Partially Paid'),
        ('paid', 'Fully Paid'),
        ('refunded', 'Refunded'),
    ]
    
    booking_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    
    booking_reference = models.CharField(
        max_length=20,
        unique=True,
        help_text="Human-readable booking reference"
    )
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    
    guest = models.ForeignKey(
        Guest,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    
    # Booking details
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0)
    
    # Actual check-in/out times
    actual_check_in = models.DateTimeField(null=True, blank=True)
    actual_check_out = models.DateTimeField(null=True, blank=True)
    
    # Pricing
    room_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Rate per night at time of booking"
    )
    
    total_nights = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    taxes = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Payment tracking
    advance_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=BOOKING_STATUS_CHOICES,
        default='pending'
    )
    
    # Special requests and notes
    special_requests = models.TextField(blank=True, null=True)
    internal_notes = models.TextField(blank=True, null=True)
    
    # Staff who handled the booking
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_bookings'
    )
    
    checked_in_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='checked_in_bookings'
    )
    
    checked_out_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='checked_out_bookings'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Booking {self.booking_reference} - {self.guest.full_name}"
    
    def save(self, *args, **kwargs):
        # Generate booking reference if not provided
        if not self.booking_reference:
            # Generate based on shop and date
            date_str = self.check_in_date.strftime('%Y%m%d')
            count = Booking.objects.filter(
                shop=self.shop,
                check_in_date=self.check_in_date
            ).count() + 1
            self.booking_reference = f"HTL{date_str}{count:03d}"
        
        # Calculate total nights and amounts
        if self.check_in_date and self.check_out_date:
            self.total_nights = (self.check_out_date - self.check_in_date).days
            self.subtotal = self.room_rate * self.total_nights
            self.total_amount = self.subtotal + self.taxes
        
        super().save(*args, **kwargs)
    
    @property
    def pending_amount(self):
        """Calculate pending payment amount"""
        return self.total_amount - self.advance_amount
    
    @property
    def duration_text(self):
        """Human readable duration"""
        if self.total_nights == 1:
            return "1 night"
        return f"{self.total_nights} nights"


class LoginSession(models.Model):
    """Model to track daily login sessions for staff"""
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='login_sessions'
    )
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='login_sessions'
    )
    
    login_time = models.DateTimeField()
    logout_time = models.DateTimeField(null=True, blank=True)
    
    # Session tracking
    total_duration = models.DurationField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    
    # Activity tracking
    last_activity = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-login_time']
    
    def __str__(self):
        return f"{self.user.username} - {self.login_time.date()}"