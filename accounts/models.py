from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """Custom User model with shop tenancy support"""
    
    USER_TYPES = [
        ('owner', 'Owner'),
        ('manager', 'Manager'),
        ('food_biller', 'Food Biller'),
        ('room_biller', 'Room Biller'),
        ('waiter', 'Waiter'),
        ('kitchen', 'Kitchen Staff'),
    ]
    
    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPES,
        default='waiter'
    )
    
    shop = models.ForeignKey(
        'shops.Shop',
        on_delete=models.CASCADE,
        related_name='employees',
        null=True,
        blank=True
    )
    
    employee_id = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Unique employee ID for login identification"
    )
    
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        null=True
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'auth_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        unique_together = ['employee_id', 'shop']
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"
    
    @property
    def shop_tenant_id(self):
        """Return the shop's tenant ID for this user"""
        return self.shop.tenant_id if self.shop else None
    
    def save(self, *args, **kwargs):
        # Generate employee_id if not provided
        if not self.employee_id and self.shop:
            # Generate a unique employee ID based on shop and username
            base_id = f"{self.shop.id}_{self.username}"
            self.employee_id = base_id
        super().save(*args, **kwargs)
