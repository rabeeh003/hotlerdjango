from django.db import models
from django.utils import timezone
from decimal import Decimal


class SubscriptionPlan(models.Model):
    """Model for subscription plans"""
    
    PLAN_TYPES = [
        ('basic', 'Basic'),
        ('standard', 'Standard'),
        ('premium', 'Premium'),
        ('enterprise', 'Enterprise'),
    ]
    
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('lifetime', 'Lifetime'),
    ]
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Name of the subscription plan"
    )
    
    plan_type = models.CharField(
        max_length=20,
        choices=PLAN_TYPES,
        default='basic'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the plan features"
    )
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Price of the plan"
    )
    
    billing_cycle = models.CharField(
        max_length=20,
        choices=BILLING_CYCLES,
        default='monthly'
    )
    
    # Features
    max_employees = models.PositiveIntegerField(
        default=5,
        help_text="Maximum number of employees allowed"
    )
    
    max_tables = models.PositiveIntegerField(
        default=10,
        help_text="Maximum number of tables/rooms allowed"
    )
    
    has_analytics = models.BooleanField(
        default=False,
        help_text="Access to analytics dashboard"
    )
    
    has_api_access = models.BooleanField(
        default=False,
        help_text="API access for integrations"
    )
    
    has_multi_location = models.BooleanField(
        default=False,
        help_text="Support for multiple business locations"
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this plan is available for subscription"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Subscription Plan'
        verbose_name_plural = 'Subscription Plans'
        ordering = ['price']
    
    def __str__(self):
        return f"{self.name} ({self.get_billing_cycle_display()})"


class SubscriptionTransaction(models.Model):
    """Model for subscription transactions/purchases"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('suspended', 'Suspended'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='subscription_transactions',
        help_text="Shop that owns this subscription"
    )
    
    subscription_plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name='transactions',
        help_text="The subscribed plan"
    )
    
    # Subscription Period
    start_date = models.DateTimeField(
        help_text="When the subscription starts"
    )
    
    end_date = models.DateTimeField(
        help_text="When the subscription ends"
    )
    
    # Pricing
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Amount paid for this subscription"
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    
    # Transaction Details
    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
        null=True,
        help_text="External payment transaction ID"
    )
    
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Payment method used (e.g., card, bank_transfer, etc.)"
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about this transaction"
    )
    
    # Auto-renewal
    auto_renew = models.BooleanField(
        default=False,
        help_text="Whether this subscription should auto-renew"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Subscription Transaction'
        verbose_name_plural = 'Subscription Transactions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.shop.business_name} - {self.subscription_plan.name} ({self.status})"
    
    @property
    def is_active(self):
        """Check if the subscription is currently active"""
        now = timezone.now()
        return (
            self.status == 'active' and
            self.payment_status == 'paid' and
            self.start_date <= now <= self.end_date
        )
    
    @property
    def is_expired(self):
        """Check if the subscription has expired"""
        return timezone.now() > self.end_date
    
    @property
    def days_remaining(self):
        """Calculate days remaining in subscription"""
        if self.is_expired:
            return 0
        delta = self.end_date - timezone.now()
        return delta.days
    
    def save(self, *args, **kwargs):
        # Auto-update status based on dates and payment
        if self.is_expired and self.status == 'active':
            self.status = 'expired'
        elif self.payment_status == 'paid' and self.status == 'pending':
            self.status = 'active'
        
        super().save(*args, **kwargs)
        
        # Update shop's current_plan if this is the active subscription
        if self.is_active and self.shop.current_plan != self:
            self.shop.current_plan = self
            self.shop.save()


class NextPlan(models.Model):
    """Model for shops' next planned subscriptions"""
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='next_plans',
        help_text="Shop that will have this plan"
    )
    
    subscription_transaction = models.ForeignKey(
        SubscriptionTransaction,
        on_delete=models.CASCADE,
        related_name='next_plan_assignments',
        help_text="The subscription transaction for the next plan"
    )
    
    scheduled_start_date = models.DateTimeField(
        help_text="When this plan should become active"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this next plan assignment is active"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Next Plan'
        verbose_name_plural = 'Next Plans'
        ordering = ['scheduled_start_date']
        unique_together = ['shop', 'subscription_transaction']
    
    def __str__(self):
        return f"{self.shop.business_name} - Next: {self.subscription_transaction.subscription_plan.name}"
