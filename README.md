# Hotler - Restaurant & Room Management API

A Django REST Framework API for managing restaurants and hotels with multi-tenancy support, user management, and subscription plans.

## Project Overview

Hotler is a comprehensive API solution for businesses in the hospitality industry. It provides:

- **Multi-tenant architecture** with shop-based isolation
- **User management** with role-based access control
- **Subscription management** with plan-based features
- **Authentication** with JWT tokens containing tenant information
- **Middleware** for automatic subscription validation

## Features

### 🏪 Shop Management
- Business categorization (Restaurant, Hotel, Food Store, Lodge, Cafe)
- Location management with GPS coordinates
- Service flags (Food/Room services)
- Tenant isolation with unique UUIDs

### 👥 User Management
- Multiple user types: Owner, Manager, Food Biller, Room Biller, Waiter
- Employee ID-based authentication
- Shop-based user isolation
- Profile management

### 💳 Subscription System
- Multiple subscription plans (Basic, Standard, Premium)
- Transaction tracking
- Auto-renewal support
- Plan feature limitations (employees, tables, analytics, API access)

### 🔒 Security & Authentication
- JWT token authentication with custom claims
- Shop tenant ID embedded in tokens
- Middleware for subscription validation
- Role-based permissions

## Quick Start

### Prerequisites
- Python 3.8+
- Django 5.2+
- PostgreSQL (optional, SQLite for development)

### Installation

1. **Clone and Setup**
```bash
cd "d:\\My folder\\BILLINCO.COM\\Hotler\\Backend"
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
```

2. **Database Setup**
```bash
python manage.py migrate
python manage.py create_sample_data
```

3. **Run Server**
```bash
python manage.py runserver
```

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User login with employee ID
- `GET /api/auth/profile/` - Get user profile
- `POST /api/auth/refresh/` - Refresh JWT token
- `POST /api/auth/logout/` - Logout user

### Shop Registration & Management
- `POST /api/shops/register/` - **Register new shop with owner (PUBLIC)**
- `GET /api/categories/` - List business categories
- `GET /api/shops/` - List shops (tenant-filtered)
- `GET /api/shops/my_shop/` - Get current user's shop
- `GET /api/shops/{id}/employees/` - List shop employees
- `GET /api/shops/{id}/subscription_status/` - Get subscription status

### Subscriptions
- `GET /api/plans/` - List subscription plans
- `GET /api/plans/featured/` - Get featured plans
- `GET /api/transactions/` - List subscription transactions
- `GET /api/transactions/active/` - Get active subscription
- `GET /api/transactions/history/` - Get subscription history

## Authentication Flow

### Login Request
```json
POST /api/auth/login/
{
  "username": "restaurant_owner",
  "password": "restaurant_owner123",
  "employee_id": "001"
}
```

### Login Response
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 2,
    "username": "restaurant_owner",
    "user_type": "owner",
    "employee_id": "001",
    "shop_name": "The Golden Spoon",
    "shop_tenant_id": "c34c265d-865a-4000-b201-39bd543b47b5"
  },
  "shop": {
    "id": 1,
    "tenant_id": "c34c265d-865a-4000-b201-39bd543b47b5",
    "business_name": "The Golden Spoon",
    "business_category": "Restaurant",
    "is_rooms_service": false,
    "is_food_service": true
  }
}
```

### Using JWT Token
```bash
curl -H "Authorization: Bearer <access_token>" http://localhost:8000/api/auth/profile/
```

## Project Structure

```
hotler/
├── accounts/           # User management
│   ├── models.py      # Custom User model
│   ├── views.py       # Authentication views
│   ├── serializers.py # User serializers
│   └── admin.py       # User admin
├── shops/             # Shop & business management
│   ├── models.py      # Shop, BusinessCategory models
│   ├── views.py       # Shop ViewSets
│   ├── serializers.py # Shop serializers
│   ├── middleware.py  # Custom middleware
│   └── admin.py       # Shop admin
├── subscriptions/     # Subscription management
│   ├── models.py      # Subscription models
│   ├── views.py       # Subscription ViewSets
│   ├── serializers.py # Subscription serializers
│   └── admin.py       # Subscription admin
└── hotler/           # Main project
    ├── settings.py   # Project settings
    ├── urls.py       # URL configuration
    └── wsgi.py       # WSGI configuration
```

## Models Overview

### User Model
- Extends Django's AbstractUser
- Includes user_type, shop, employee_id
- Shop-based tenant isolation

### Shop Model
- Business information and categorization
- Location data (GPS coordinates)
- Service flags and subscription links
- Unique tenant_id for isolation

### Subscription Models
- SubscriptionPlan: Available plans with features
- SubscriptionTransaction: Purchase records
- NextPlan: Scheduled future subscriptions

## Middleware

### ShopPlanValidationMiddleware
- Validates active subscriptions on each request
- Automatically updates shop status based on subscription
- Blocks access for expired subscriptions

### TenantIsolationMiddleware
- Extracts tenant information from JWT tokens
- Ensures tenant consistency
- Adds tenant context to requests

### APIResponseMiddleware
- Standardizes API response format
- Adds metadata to successful responses

## Test Accounts

The system comes with pre-configured test accounts:

| Username | Password | Role | Shop | Employee ID |
|----------|----------|------|------|-------------|
| admin | admin123 | Superuser | - | - |
| restaurant_owner | restaurant_owner123 | Owner | The Golden Spoon | 001 |
| restaurant_manager | restaurant_manager123 | Manager | The Golden Spoon | 002 |
| hotel_owner | hotel_owner123 | Owner | Grand Plaza Hotel | H001 |

## Testing

Run the included test script:
```bash
python test_api.py
```

This tests:
- User authentication with shop context
- Profile retrieval
- Business categories listing
- Shop information access
- Subscription data retrieval

## Deployment Considerations

### Environment Variables
Create a `.env` file:
```env
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=postgres://user:password@localhost/hotler
ALLOWED_HOSTS=yourdomain.com
```

### Production Settings
- Use PostgreSQL for production
- Configure proper CORS settings
- Set up SSL/HTTPS
- Configure static file serving
- Use environment-based configuration

## Key Features Implemented

✅ **Multi-tenant Shop System** - Each shop has a unique tenant ID  
✅ **Employee Authentication** - Login with username + password + employee_id  
✅ **JWT with Shop Context** - Tokens contain shop tenant information  
✅ **Subscription Management** - Plans, transactions, and validation  
✅ **Middleware Validation** - Automatic subscription checking  
✅ **Role-based Access** - Owner, Manager, Staff permissions  
✅ **Tenant Isolation** - Users only see their shop's data  
✅ **Admin Interface** - Full Django admin for management  

## React Integration

### Shop Registration

The API provides a comprehensive endpoint for registering new shops from React applications:

```javascript
const registerShop = async (formData) => {
  const response = await fetch('/api/shops/register/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      // Shop details
      business_name: formData.businessName,
      business_category: formData.categoryId,
      business_description: formData.description,
      is_food_service: formData.hasFood,
      is_rooms_service: formData.hasRooms,
      phone: formData.phone,
      place: formData.address,
      
      // Owner details
      owner_username: formData.username,
      owner_email: formData.email,
      owner_password: formData.password,
      owner_password_confirm: formData.passwordConfirm,
      owner_first_name: formData.firstName,
      owner_last_name: formData.lastName,
    }),
  });
  
  if (response.ok) {
    const result = await response.json();
    // Registration successful - shop and owner created
    // Automatic 30-day trial subscription activated
    return result;
  }
};
```

### Authentication Flow

```javascript
const login = async (username, password, employeeId) => {
  const response = await fetch('/api/auth/login/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password, employee_id: employeeId }),
  });
  
  if (response.ok) {
    const data = await response.json();
    // Store tokens and shop context
    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('shop_tenant_id', data.shop.tenant_id);
    return data;
  }
};
```

## API Response Format

All API responses follow a consistent format:

### Success Response
```json
{
  "data": {...},
  "timestamp": "2025-08-25T17:17:00.213416Z",
  "success": true
}
```

### Error Response
```json
{
  "error": "Error message",
  "code": "ERROR_CODE",
  "details": {...}
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is proprietary software for BILLINCO.COM.

---

**Hotler API** - Empowering hospitality businesses with robust management tools.