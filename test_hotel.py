import requests
import json

response = requests.post('http://127.0.0.1:8000/api/auth/login/', json={
    'username': 'hotel_owner', 
    'password': 'hotel_owner123', 
    'employee_id': 'H001'
})

print(f'Hotel Owner Login Status: {response.status_code}')
if response.status_code == 200:
    data = response.json()
    print(f'Shop: {data.get("shop", {}).get("business_name", "None")}')
    print(f'Tenant ID: {data.get("shop", {}).get("tenant_id", "None")}')
else:
    print(f'Error: {response.text}')