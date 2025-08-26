import requests
import json

# Test login with the newly created user
login_response = requests.post('http://127.0.0.1:8000/api/auth/login/', json={
    'username': 'testcafeowner',
    'password': 'testpass123',
    'employee_id': '001'
})

print(f'Login Status: {login_response.status_code}')
if login_response.status_code == 200:
    print('✅ LOGIN SUCCESS!')
    data = login_response.json()
    print(f'Shop: {data.get("shop", {}).get("business_name", "Unknown")}')
    print(f'User Type: {data.get("user", {}).get("user_type", "Unknown")}')
    print(f'Tenant ID: {data.get("shop", {}).get("tenant_id", "Unknown")}')
    
    # Test accessing shop data
    token = data.get('access_token')
    if token:
        print('\n=== Testing API Access ===')
        shop_response = requests.get(
            'http://127.0.0.1:8000/api/shops/my_shop/',
            headers={'Authorization': f'Bearer {token}'}
        )
        print(f'My Shop API Status: {shop_response.status_code}')
        if shop_response.status_code == 200:
            shop_data = shop_response.json()
            print(f'✅ Can access shop: {shop_data.get("business_name", "Unknown")}')
        else:
            print(f'❌ Shop access failed: {shop_response.text}')
else:
    print(f'❌ LOGIN FAILED: {login_response.text}')