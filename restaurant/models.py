from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class FoodCategory(models.Model):
    """Model for food categories (Appetizers, Main Course, Desserts, etc.)"""
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='food_categories'
    )
    
    name = models.CharField(
        max_length=100,
        help_text="e.g., Appetizers, Main Course, Desserts, Beverages"
    )
    
    description = models.TextField(blank=True, null=True)
    
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Order to display categories in menu"
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['shop', 'name']
        ordering = ['shop', 'display_order', 'name']
    
    def __str__(self):
        return f"{self.shop.business_name} - {self.name}"


class FoodItem(models.Model):
    """Model for food items/menu items"""
    
    AVAILABILITY_CHOICES = [
        ('available', 'Available'),
        ('out_of_stock', 'Out of Stock'),
        ('discontinued', 'Discontinued'),
        ('seasonal', 'Seasonal'),
    ]
    
    SPICE_LEVEL_CHOICES = [
        ('none', 'No Spice'),
        ('mild', 'Mild'),
        ('medium', 'Medium'),
        ('hot', 'Hot'),
        ('very_hot', 'Very Hot'),
    ]
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='food_items'
    )
    
    category = models.ForeignKey(
        FoodCategory,
        on_delete=models.CASCADE,
        related_name='items'
    )
    
    name = models.CharField(
        max_length=200,
        help_text="Name of the food item"
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the food item"
    )
    
    # Pricing
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Price per unit"
    )
    
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Cost to prepare this item"
    )
    
    # Availability and limits
    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='available'
    )
    
    daily_limit = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Maximum quantity available per day (null = unlimited)"
    )
    
    current_stock = models.PositiveIntegerField(
        default=0,
        help_text="Current available quantity for today"
    )
    
    # Food properties
    spice_level = models.CharField(
        max_length=20,
        choices=SPICE_LEVEL_CHOICES,
        default='none'
    )
    
    prep_time = models.PositiveIntegerField(
        default=15,
        help_text="Preparation time in minutes"
    )
    
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    
    # Nutrition (optional)
    calories = models.PositiveIntegerField(null=True, blank=True)
    
    # Display and ordering
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Order to display items in category"
    )
    
    image = models.URLField(
        blank=True,
        null=True,
        help_text="URL to food item image"
    )
    
    # Statistics
    total_orders = models.PositiveIntegerField(default=0)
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
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['shop', 'name']
        ordering = ['shop', 'category', 'display_order', 'name']
    
    def __str__(self):
        return f"{self.name} - ₹{self.price}"
    
    @property
    def is_available(self):
        """Check if item is available for ordering"""
        if self.availability != 'available':
            return False
        if self.daily_limit and self.current_stock <= 0:
            return False
        return True
    
    @property
    def profit_margin(self):
        """Calculate profit margin percentage"""
        if not self.cost_price or self.cost_price == 0:
            return 0
        return ((self.price - self.cost_price) / self.price) * 100


class Table(models.Model):
    """Model for restaurant tables"""
    
    TABLE_STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('reserved', 'Reserved'),
        ('cleaning', 'Being Cleaned'),
        ('out_of_service', 'Out of Service'),
    ]
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='tables'
    )
    
    table_number = models.CharField(
        max_length=20,
        help_text="Table number or identifier"
    )
    
    capacity = models.PositiveIntegerField(
        default=4,
        help_text="Number of seats"
    )
    
    status = models.CharField(
        max_length=20,
        choices=TABLE_STATUS_CHOICES,
        default='available'
    )
    
    # Location in restaurant
    section = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="e.g., Main Hall, Terrace, Private Room"
    )
    
    # Features
    is_smoking = models.BooleanField(default=False)
    is_wheelchair_accessible = models.BooleanField(default=True)
    has_power_outlet = models.BooleanField(default=False)
    
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Special notes about this table"
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['shop', 'table_number']
        ordering = ['shop', 'table_number']
    
    def __str__(self):
        return f"Table {self.table_number} (Capacity: {self.capacity})"
    
    @property
    def is_available(self):
        """Check if table is available"""
        return self.status == 'available'


class Order(models.Model):
    """Model for restaurant orders"""
    
    ORDER_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Being Prepared'),
        ('ready', 'Ready to Serve'),
        ('served', 'Served'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    ORDER_TYPE_CHOICES = [
        ('dine_in', 'Dine In'),
        ('takeaway', 'Takeaway'),
        ('delivery', 'Delivery'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Payment Pending'),
        ('partial', 'Partially Paid'),
        ('paid', 'Fully Paid'),
        ('refunded', 'Refunded'),
    ]
    
    order_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    
    order_number = models.CharField(
        max_length=20,
        unique=True,
        help_text="Human-readable order number"
    )
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='orders'
    )
    
    table = models.ForeignKey(
        Table,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )
    
    # Customer information (for takeaway/delivery)
    customer_name = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )
    
    customer_phone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    
    customer_address = models.TextField(
        blank=True,
        null=True
    )
    
    # Order details
    order_type = models.CharField(
        max_length=20,
        choices=ORDER_TYPE_CHOICES,
        default='dine_in'
    )
    
    status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='pending'
    )
    
    # Pricing
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    
    # Staff tracking
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_orders'
    )
    
    served_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='served_orders'
    )
    
    # Special instructions
    special_instructions = models.TextField(
        blank=True,
        null=True
    )
    
    # Timing
    estimated_time = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Estimated preparation time in minutes"
    )
    
    order_time = models.DateTimeField(auto_now_add=True)
    ready_time = models.DateTimeField(null=True, blank=True)
    served_time = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order {self.order_number} - {self.get_order_type_display()}"
    
    def save(self, *args, **kwargs):
        # Generate order number if not provided
        if not self.order_number:
            from datetime import datetime
            date_str = datetime.now().strftime('%Y%m%d')
            count = Order.objects.filter(
                shop=self.shop,
                created_at__date=datetime.now().date()
            ).count() + 1
            self.order_number = f"ORD{date_str}{count:03d}"
        
        super().save(*args, **kwargs)
    
    @property
    def pending_amount(self):
        """Calculate pending payment amount"""
        return self.total_amount  # Simplified - would track payments separately


class OrderItem(models.Model):
    """Model for individual items in an order"""
    
    ITEM_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('preparing', 'Being Prepared'),
        ('ready', 'Ready'),
        ('served', 'Served'),
        ('cancelled', 'Cancelled'),
    ]
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    
    food_item = models.ForeignKey(
        FoodItem,
        on_delete=models.CASCADE,
        related_name='order_items'
    )
    
    quantity = models.PositiveIntegerField(default=1)
    
    # Price at time of order (in case item price changes)
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    
    status = models.CharField(
        max_length=20,
        choices=ITEM_STATUS_CHOICES,
        default='pending'
    )
    
    # Kitchen tracking
    preparation_start = models.DateTimeField(null=True, blank=True)
    preparation_end = models.DateTimeField(null=True, blank=True)
    
    # Special instructions for this item
    special_instructions = models.TextField(
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return f"{self.food_item.name} x{self.quantity}"
    
    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)
    
    @property
    def preparation_time(self):
        """Calculate actual preparation time"""
        if self.preparation_start and self.preparation_end:
            return self.preparation_end - self.preparation_start
        return None


class StockMovement(models.Model):
    """Model to track food item stock movements"""
    
    MOVEMENT_TYPE_CHOICES = [
        ('restock', 'Daily Restock'),
        ('sale', 'Sale/Order'),
        ('waste', 'Waste/Spoiled'),
        ('adjustment', 'Stock Adjustment'),
    ]
    
    food_item = models.ForeignKey(
        FoodItem,
        on_delete=models.CASCADE,
        related_name='stock_movements'
    )
    
    movement_type = models.CharField(
        max_length=20,
        choices=MOVEMENT_TYPE_CHOICES
    )
    
    quantity = models.IntegerField(
        help_text="Positive for increase, negative for decrease"
    )
    
    previous_stock = models.PositiveIntegerField()
    new_stock = models.PositiveIntegerField()
    
    reference_order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Related order if movement type is 'sale'"
    )
    
    notes = models.TextField(blank=True, null=True)
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.food_item.name} - {self.get_movement_type_display()} ({self.quantity:+d})"