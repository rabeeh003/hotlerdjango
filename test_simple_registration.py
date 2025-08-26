import requests
import json

# Test the registration endpoint
response = requests.post('http://127.0.0.1:8000/api/shops/register/', json={
    'business_name': 'Test Cafe Shop',
    'business_category': 1,
    'owner_username': 'testcafeowner',
    'owner_email': 'test@cafeshop.com',
    'owner_password': 'testpass123',
    'owner_password_confirm': 'testpass123',
    'is_food_service': True
})

print(f'Status: {response.status_code}')
if response.status_code == 201:
    print('SUCCESS - Shop and owner created!')
    data = response.json()
    print(f'Shop: {data.get("shop", {}).get("business_name", "Unknown")}')
    print(f'Owner: {data.get("owner", {}).get("username", "Unknown")}')
    print(f'Tenant ID: {data.get("shop", {}).get("tenant_id", "Unknown")}')
    print(f'Employee ID: {data.get("owner", {}).get("employee_id", "Unknown")}')
else:
    print(f'Error: {response.text}')