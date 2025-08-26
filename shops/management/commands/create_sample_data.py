from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from shops.models import BusinessCategory, Shop
from subscriptions.models import SubscriptionPlan, SubscriptionTransaction

User = get_user_model()


class Command(BaseCommand):
    help = 'Create sample data for testing the Hotler API'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create Business Categories
        categories = [
            {'name': 'Restaurant', 'description': 'Full-service restaurants'},
            {'name': 'Hotel', 'description': 'Hotels and lodging'},
            {'name': 'Food Store', 'description': 'Food retail stores'},
            {'name': 'Lodge', 'description': 'Small lodging facilities'},
            {'name': 'Cafe', 'description': 'Coffee shops and cafes'},
        ]

        for cat_data in categories:
            category, created = BusinessCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            if created:
                self.stdout.write(f'  Created category: {category.name}')

        # Create Subscription Plans
        plans = [
            {
                'name': 'Basic Plan',
                'plan_type': 'basic',
                'description': 'Perfect for small businesses',
                'price': 29.99,
                'billing_cycle': 'monthly',
                'max_employees': 5,
                'max_tables': 10,
                'has_analytics': False,
                'has_api_access': False,
                'has_multi_location': False,
            },
            {
                'name': 'Standard Plan',
                'plan_type': 'standard',
                'description': 'Great for growing businesses',
                'price': 59.99,
                'billing_cycle': 'monthly',
                'max_employees': 15,
                'max_tables': 25,
                'has_analytics': True,
                'has_api_access': False,
                'has_multi_location': False,
            },
            {
                'name': 'Premium Plan',
                'plan_type': 'premium',
                'description': 'Complete solution for established businesses',
                'price': 99.99,
                'billing_cycle': 'monthly',
                'max_employees': 50,
                'max_tables': 100,
                'has_analytics': True,
                'has_api_access': True,
                'has_multi_location': True,
            },
        ]

        for plan_data in plans:
            plan, created = SubscriptionPlan.objects.get_or_create(
                name=plan_data['name'],
                defaults=plan_data
            )
            if created:
                self.stdout.write(f'  Created subscription plan: {plan.name}')

        # Create Sample Shops
        restaurant_category = BusinessCategory.objects.get(name='Restaurant')
        hotel_category = BusinessCategory.objects.get(name='Hotel')

        shops_data = [
            {
                'business_name': 'The Golden Spoon',
                'business_category': restaurant_category,
                'business_description': 'Fine dining restaurant with international cuisine',
                'is_rooms_service': False,
                'is_food_service': True,
                'phone': '+1234567890',
                'place': '123 Main Street, Downtown',
                'latitude': 40.7128,
                'longitude': -74.0060,
            },
            {
                'business_name': 'Grand Plaza Hotel',
                'business_category': hotel_category,
                'business_description': 'Luxury hotel with restaurant and conference facilities',
                'is_rooms_service': True,
                'is_food_service': True,
                'phone': '+1234567891',
                'place': '456 Grand Avenue, City Center',
                'latitude': 40.7589,
                'longitude': -73.9851,
            },
        ]

        created_shops = []
        for shop_data in shops_data:
            shop, created = Shop.objects.get_or_create(
                business_name=shop_data['business_name'],
                defaults=shop_data
            )
            if created:
                self.stdout.write(f'  Created shop: {shop.business_name}')
                created_shops.append(shop)

        # Create Subscription Transactions for shops
        standard_plan = SubscriptionPlan.objects.get(name='Standard Plan')
        premium_plan = SubscriptionPlan.objects.get(name='Premium Plan')

        for i, shop in enumerate(created_shops):
            plan = standard_plan if i == 0 else premium_plan
            
            # Create active subscription
            start_date = timezone.now() - timedelta(days=10)
            end_date = timezone.now() + timedelta(days=20)
            
            transaction, created = SubscriptionTransaction.objects.get_or_create(
                shop=shop,
                subscription_plan=plan,
                defaults={
                    'start_date': start_date,
                    'end_date': end_date,
                    'amount_paid': plan.price,
                    'status': 'active',
                    'payment_status': 'paid',
                    'payment_method': 'credit_card',
                    'auto_renew': True,
                }
            )
            
            if created:
                # Update shop's current plan
                shop.current_plan = transaction
                shop.save()
                self.stdout.write(f'  Created subscription for {shop.business_name}')

        # Create Sample Users
        users_data = [
            {
                'username': 'restaurant_owner',
                'email': 'owner@goldenspoon.com',
                'first_name': 'John',
                'last_name': 'Smith',
                'user_type': 'owner',
                'shop': created_shops[0] if created_shops else None,
                'employee_id': '001',
                'phone_number': '+1234567892',
            },
            {
                'username': 'restaurant_manager',
                'email': 'manager@goldenspoon.com',
                'first_name': 'Jane',
                'last_name': 'Doe',
                'user_type': 'manager',
                'shop': created_shops[0] if created_shops else None,
                'employee_id': '002',
                'phone_number': '+1234567893',
            },
            {
                'username': 'hotel_owner',
                'email': 'owner@grandplaza.com',
                'first_name': 'Robert',
                'last_name': 'Johnson',
                'user_type': 'owner',
                'shop': created_shops[1] if len(created_shops) > 1 else None,
                'employee_id': 'H001',
                'phone_number': '+1234567894',
            },
        ]

        for user_data in users_data:
            if User.objects.filter(username=user_data['username']).exists():
                continue
                
            username = user_data.pop('username')
            password = username + '123'  # Simple password for testing
            user = User.objects.create_user(
                username=username,
                password=password,
                **user_data
            )
            self.stdout.write(f'  Created user: {user.username} (password: {password})')

        self.stdout.write(
            self.style.SUCCESS(
                '\nSample data created successfully!\n'
                '\nTest Accounts:\n'
                '- Admin: admin / admin123\n'
                '- Restaurant Owner: restaurant_owner / restaurant_owner123\n'
                '- Restaurant Manager: restaurant_manager / restaurant_manager123\n'
                '- Hotel Owner: hotel_owner / hotel_owner123\n'
                '\nAPI Endpoints:\n'
                '- POST /api/auth/login/\n'
                '- GET /api/auth/profile/\n'
                '- GET /api/categories/\n'
                '- GET /api/shops/\n'
                '- GET /api/subscriptions/plans/\n'
                '- GET /api/subscriptions/transactions/\n'
            )
        )