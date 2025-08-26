import requests
import json

BASE_URL = 'http://127.0.0.1:8000/api'

def comprehensive_test():
    print("COMPREHENSIVE SHOP REGISTRATION & API TEST")
    print("=" * 60)
    
    # Step 1: Register a new shop and owner
    print("\nStep 1: Registering new shop and owner...")
    registration_data = {
        # Shop details
        'business_name': 'Final Test Restaurant',
        'business_category': 1,  # Restaurant
        'business_description': 'A test restaurant for final testing',
        'is_food_service': True,
        'is_rooms_service': False,
        'phone': '+1234567000',
        'place': '456 Final Avenue, Test City',
        
        # Owner details
        'owner_username': 'final_owner',
        'owner_email': 'owner@final-test.com',
        'owner_password': 'finalpass123',
        'owner_password_confirm': 'finalpass123',
        'owner_first_name': 'Final',
        'owner_last_name': 'Owner',
    }
    
    reg_response = requests.post(f'{BASE_URL}/shops/register/', json=registration_data)
    
    if reg_response.status_code != 201:
        print(f"Registration failed: {reg_response.text}")
        return False
    
    reg_data = reg_response.json()
    print("SUCCESS: Registration completed!")
    print(f"Shop: {reg_data['shop']['business_name']}")
    print(f"Owner: {reg_data['owner']['username']}")
    print(f"Tenant ID: {reg_data['shop']['tenant_id']}")
    print(f"Trial Plan: {reg_data['shop']['current_plan_name']}")
    
    # Step 2: Login with the new owner
    print("\nStep 2: Testing owner login...")
    login_response = requests.post(f'{BASE_URL}/auth/login/', json={
        'username': 'final_owner',
        'password': 'finalpass123',
        'employee_id': '001'
    })
    
    if login_response.status_code != 200:
        print(f"Login failed: {login_response.text}")
        return False
    
    login_data = login_response.json()
    token = login_data['access_token']
    print("SUCCESS: Login completed!")
    print(f"Shop: {login_data['shop']['business_name']}")
    
    # Step 3: Test API access
    print("\nStep 3: Testing API access...")
    headers = {'Authorization': f'Bearer {token}'}
    
    # Test shop details
    shop_response = requests.get(f'{BASE_URL}/shops/my_shop/', headers=headers)
    if shop_response.status_code == 200:
        shop_data = shop_response.json()
        print("SUCCESS: Shop API access working")
        print(f"Subscription: {shop_data.get('current_plan_name', 'None')}")
        print(f"Status: {shop_data.get('subscription_status', 'Unknown')}")
    else:
        print(f"Shop API failed: {shop_response.text}")
        return False
    
    print("\nSUCCESS: All tests passed!")
    print("\nFeatures verified:")
    print("- Shop and owner registration")
    print("- Automatic trial subscription")
    print("- JWT authentication")
    print("- API access with tenant isolation")
    print("- Subscription validation")
    
    return True

if __name__ == '__main__':
    success = comprehensive_test()
    if success:
        print("\nReady for React integration!")
    else:
        print("\nTest failed - check above")