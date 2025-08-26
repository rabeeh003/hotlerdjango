import requests
import json

# Test registration with trial subscription
print("=== Testing Registration with Trial Subscription ===")

response = requests.post('http://127.0.0.1:8000/api/shops/register/', json={
    'business_name': 'Trial Restaurant',
    'business_category': 1,
    'owner_username': 'trialowner',
    'owner_email': 'trial@restaurant.com',
    'owner_password': 'trialpass123',
    'owner_password_confirm': 'trialpass123',
    'business_description': 'A trial restaurant for testing',
    'is_food_service': True,
    'phone': '+1234567777'
})

print(f'Registration Status: {response.status_code}')
if response.status_code == 201:
    print('✅ Registration SUCCESS!')
    data = response.json()
    print(f'Shop: {data.get("shop", {}).get("business_name", "Unknown")}')
    print(f'Owner: {data.get("owner", {}).get("username", "Unknown")}')
    
    # Now test login
    print('\\n=== Testing Login ===')
    login_response = requests.post('http://127.0.0.1:8000/api/auth/login/', json={
        'username': 'trialowner',
        'password': 'trialpass123',
        'employee_id': '001'
    })
    
    print(f'Login Status: {login_response.status_code}')
    if login_response.status_code == 200:
        print('✅ LOGIN SUCCESS!')
        login_data = login_response.json()
        print(f'Shop: {login_data.get("shop", {}).get("business_name", "Unknown")}')
        
        # Test accessing my shop data
        token = login_data.get('access_token')
        if token:
            print('\\n=== Testing API Access ===')
            shop_response = requests.get(
                'http://127.0.0.1:8000/api/shops/my_shop/',
                headers={'Authorization': f'Bearer {token}'}
            )
            print(f'My Shop API Status: {shop_response.status_code}')
            if shop_response.status_code == 200:
                shop_data = shop_response.json()
                print(f'✅ Shop: {shop_data.get("business_name", "Unknown")}')
                print(f'✅ Subscription: {shop_data.get("current_plan_name", "None")}')
                print(f'✅ Status: {shop_data.get("subscription_status", "Unknown")}')
            else:
                print(f'❌ Shop access failed: {shop_response.text}')
    else:
        print(f'❌ LOGIN FAILED: {login_response.text}')
else:
    print(f'❌ Registration failed: {response.text}')