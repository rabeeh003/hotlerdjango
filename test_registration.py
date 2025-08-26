import requests
import json

BASE_URL = 'http://127.0.0.1:8000/api'

def test_shop_registration():
    """Test the new shop and owner registration endpoint"""
    url = f'{BASE_URL}/shops/register/'
    
    # First, get available business categories
    categories_response = requests.post(f'{BASE_URL}/auth/login/', json={
        'username': 'admin',
        'password': 'admin123'
    })
    
    if categories_response.status_code == 200:
        admin_token = categories_response.json().get('access_token')
        categories_response = requests.get(
            f'{BASE_URL}/categories/',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        
        if categories_response.status_code == 200:
            categories = categories_response.json().get('results', [])
            restaurant_category = next((cat for cat in categories if cat['name'] == 'Restaurant'), None)
            
            if restaurant_category:
                # Test data for new shop registration
                registration_data = {
                    # Shop details
                    'business_name': 'New Test Cafe',
                    'business_category': restaurant_category['id'],
                    'business_description': 'A cozy cafe for testing',
                    'is_rooms_service': False,
                    'is_food_service': True,
                    'phone': '+1234567899',
                    'place': '789 Test Street, Test City',
                    'latitude': 40.7589,
                    'longitude': -73.9851,
                    
                    # Owner details
                    'owner_username': 'cafe_owner_test',
                    'owner_email': 'owner@testcafe.com',
                    'owner_password': 'testpassword123',
                    'owner_password_confirm': 'testpassword123',
                    'owner_first_name': 'Test',
                    'owner_last_name': 'Owner',
                    'owner_phone_number': '+1234567898'
                }
                
                print("=== SHOP REGISTRATION TEST ===")
                print(f"Testing URL: {url}")
                print(f"Registration data: {json.dumps(registration_data, indent=2)}")
                
                response = requests.post(url, json=registration_data)
                print(f"\nStatus: {response.status_code}")
                
                if response.status_code == 201:
                    print("✅ SUCCESS - Shop and owner created!")
                    print(f"Response: {json.dumps(response.json(), indent=2)}")
                    
                    # Test login with the new owner
                    print("\n=== TESTING NEW OWNER LOGIN ===")
                    login_response = requests.post(f'{BASE_URL}/auth/login/', json={
                        'username': 'cafe_owner_test',
                        'password': 'testpassword123',
                        'employee_id': '001'
                    })
                    
                    print(f"Login Status: {login_response.status_code}")
                    if login_response.status_code == 200:
                        print("✅ New owner can login successfully!")
                        login_data = login_response.json()
                        print(f"Shop: {login_data.get('shop', {}).get('business_name', 'Unknown')}")
                        print(f"Tenant ID: {login_data.get('shop', {}).get('tenant_id', 'Unknown')}")
                    else:
                        print(f"❌ Login failed: {login_response.text}")
                        
                else:
                    print(f"❌ FAILED - Registration failed")
                    print(f"Error: {response.text}")
            else:
                print("❌ Could not find Restaurant category")
        else:
            print(f"❌ Failed to get categories: {categories_response.text}")
    else:
        print(f"❌ Admin login failed: {categories_response.text}")

def test_validation_errors():
    """Test validation error handling"""
    url = f'{BASE_URL}/shops/register/'
    
    print("\n=== TESTING VALIDATION ERRORS ===")
    
    # Test with missing required fields
    invalid_data = {
        'business_name': '',  # Empty name
        'owner_username': 'test',
        'owner_email': 'invalid-email',  # Invalid email
        'owner_password': '123',  # Too short password
        'owner_password_confirm': '456',  # Mismatched password
    }
    
    response = requests.post(url, json=invalid_data)
    print(f"Validation test status: {response.status_code}")
    if response.status_code == 400:
        print("✅ Validation errors caught correctly")
        print(f"Errors: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"❌ Expected validation errors, got: {response.text}")

if __name__ == '__main__':
    print("Testing Shop Registration API")
    print("=" * 50)
    
    test_shop_registration()
    test_validation_errors()