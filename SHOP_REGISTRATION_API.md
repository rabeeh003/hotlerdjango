# Shop Registration API Documentation

## Overview

The Shop Registration API allows creating a new shop along with its owner user in a single request. This is designed for onboarding new businesses to the platform from React frontend applications.

## Endpoint

```
POST /api/shops/register/
```

**Authentication**: Not required (public endpoint)

## Request Body

```json
{
  // Shop Details (Required)
  "business_name": "string",           // Unique business name
  "business_category": number,         // ID of business category (1=Restaurant, 2=Hotel, etc.)
  
  // Shop Details (Optional)
  "business_description": "string",    // Description of the business
  "is_rooms_service": boolean,         // Default: false
  "is_food_service": boolean,          // Default: false
  "phone": "string",                   // Phone number (+1234567890 format)
  "place": "string",                   // Business address
  "latitude": number,                  // GPS latitude (decimal)
  "longitude": number,                 // GPS longitude (decimal)
  
  // Owner Details (Required)
  "owner_username": "string",          // Unique username for the owner
  "owner_email": "string",             // Unique email address
  "owner_password": "string",          // Password (min 8 characters)
  "owner_password_confirm": "string",  // Password confirmation
  
  // Owner Details (Optional)
  "owner_first_name": "string",        // Owner's first name
  "owner_last_name": "string",         // Owner's last name
  "owner_phone_number": "string"       // Owner's phone number
}
```

## Response

### Success Response (201 Created)

```json
{
  "shop": {
    "id": 1,
    "business_name": "My Restaurant",
    "business_category": 1,
    "business_category_name": "Restaurant",
    "business_description": "A great restaurant",
    "is_rooms_service": false,
    "is_food_service": true,
    "tenant_id": "c34c265d-865a-4000-b201-39bd543b47b5",
    "phone": "+1234567890",
    "place": "123 Main Street",
    "latitude": "40.712800",
    "longitude": "-74.006000",
    "is_active": true,
    "employees_count": 1,
    "current_plan_name": "Trial Plan",
    "subscription_status": "active",
    "is_subscription_active": true,
    "created_at": "2025-08-25T17:13:21.966178Z",
    "updated_at": "2025-08-25T17:13:22.014176Z"
  },
  "owner": {
    "id": 2,
    "username": "restaurant_owner",
    "email": "owner@restaurant.com",
    "first_name": "John",
    "last_name": "Smith",
    "user_type": "owner",
    "employee_id": "001",
    "phone_number": "+1234567892",
    "is_active": true,
    "shop_name": "My Restaurant",
    "shop_tenant_id": "c34c265d-865a-4000-b201-39bd543b47b5",
    "date_joined": "2025-08-25T17:13:37.110365Z",
    "last_login": null
  },
  "message": "Shop and owner created successfully"
}
```

### Error Response (400 Bad Request)

```json
{
  "business_name": ["A shop with this business name already exists"],
  "owner_username": ["A user with this username already exists"],
  "owner_email": ["A user with this email already exists"],
  "owner_password": ["Passwords don't match"]
}
```

## Features

### Automatic Trial Subscription
- Every new shop automatically gets a 30-day trial subscription
- Trial plan includes:
  - Max 3 employees
  - Max 5 tables/rooms
  - Basic features (no analytics, no API access)
  - Free of charge

### Unique Tenant ID
- Each shop gets a unique UUID as tenant_id
- Ensures complete data isolation between shops

### Owner User Creation
- Owner user is automatically created with `user_type: "owner"`
- Employee ID is automatically assigned (001 for owner)
- Owner is immediately associated with the shop

### Validation
- Business name must be unique across all shops
- Username and email must be unique across all users
- Password confirmation is required
- Employee ID is unique per shop (not globally)

## Usage Examples

### JavaScript (React)

```javascript
const registerShop = async (shopData) => {
  try {
    const response = await fetch('/api/shops/register/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        // Shop details
        business_name: shopData.businessName,
        business_category: shopData.categoryId,
        business_description: shopData.description,
        is_food_service: shopData.hasFood,
        is_rooms_service: shopData.hasRooms,
        phone: shopData.phone,
        place: shopData.address,
        
        // Owner details
        owner_username: shopData.ownerUsername,
        owner_email: shopData.ownerEmail,
        owner_password: shopData.password,
        owner_password_confirm: shopData.passwordConfirm,
        owner_first_name: shopData.firstName,
        owner_last_name: shopData.lastName,
        owner_phone_number: shopData.ownerPhone,
      }),
    });

    if (response.ok) {
      const result = await response.json();
      console.log('Registration successful:', result);
      
      // Now you can login the user
      return result;
    } else {
      const errors = await response.json();
      console.error('Registration failed:', errors);
      throw new Error('Registration failed');
    }
  } catch (error) {
    console.error('Network error:', error);
    throw error;
  }
};
```

### After Registration

After successful registration, you can immediately use the owner credentials to login:

```javascript
const loginAfterRegistration = async (username, password) => {
  const response = await fetch('/api/auth/login/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      username: username,
      password: password,
      employee_id: '001', // Owner always gets 001
    }),
  });

  if (response.ok) {
    const loginData = await response.json();
    // Store the access_token for future API calls
    localStorage.setItem('access_token', loginData.access_token);
    localStorage.setItem('refresh_token', loginData.refresh_token);
    return loginData;
  }
};
```

## Business Categories

To get available business categories before registration:

```
GET /api/categories/
```

Requires authentication, so you might want to provide a public endpoint or use admin credentials to fetch categories.

## Related Endpoints

- `POST /api/auth/login/` - Login with created credentials
- `GET /api/shops/my_shop/` - Get shop details (requires authentication)
- `GET /api/plans/` - View available subscription plans
- `GET /api/transactions/` - View subscription history

## Notes

- The endpoint is public (no authentication required) for easy integration with registration forms
- Automatic trial subscription ensures immediate platform access
- Complete transaction ensures either both shop and owner are created, or neither
- Unique constraints prevent duplicate registrations
- Employee ID generation ensures no conflicts within the shop