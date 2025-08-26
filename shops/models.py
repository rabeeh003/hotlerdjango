from django.db import models
from django.core.validators import RegexValidator
import uuid


class BusinessCategory(models.Model):
    """Model for business categories"""
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="e.g., restaurant, hotel, food_stores, rooms, lodge"
    )
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Business Category'
        verbose_name_plural = 'Business Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Shop(models.Model):
    """Model for shop/business management with tenancy"""
    
    # Business Information
    business_name = models.CharField(
        max_length=200,
        help_text="Name of the business"
    )
    
    business_category = models.ForeignKey(
        BusinessCategory,
        on_delete=models.PROTECT,
        related_name='shops',
        help_text="Type of business (restaurant, hotel, etc.)"
    )
    
    business_description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the business"
    )
    
    # Service Flags
    is_rooms_service = models.BooleanField(
        default=False,
        help_text="Does this business provide room services?"
    )
    
    is_food_service = models.BooleanField(
        default=False,
        help_text="Does this business provide food services?"
    )
    
    # Tenant and Employee Management
    tenant_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        help_text="Unique tenant identifier for this shop"
    )
    
    # Subscription Management
    current_plan = models.ForeignKey(
        'subscriptions.SubscriptionTransaction',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_shops',
        help_text="Current active subscription plan"
    )
    
    # Location and Contact
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        null=True
    )
    
    place = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Business address/location"
    )
    
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Latitude coordinate"
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Longitude coordinate"
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        help_text="Managed by token checking middleware based on subscription plan"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Shop'
        verbose_name_plural = 'Shops'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.business_name
    
    @property
    def employees_count(self):
        """Return the number of employees in this shop"""
        return self.employees.count()
    
    @property
    def is_subscription_active(self):
        """Check if the current subscription plan is active"""
        if not self.current_plan:
            return False
        return self.current_plan.is_active
    
    def get_next_plans(self):
        """Get list of next planned subscriptions"""
        return self.next_plans.filter(is_active=True).order_by('start_date')
    
    def save(self, *args, **kwargs):
        # Auto-generate tenant_id if not provided
        if not self.tenant_id:
            self.tenant_id = uuid.uuid4()
        super().save(*args, **kwargs)
