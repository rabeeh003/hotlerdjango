import requests
import json

# API base URL
BASE_URL = 'http://127.0.0.1:8000/api'

def test_login():
    """Test user login with employee authentication"""
    url = f'{BASE_URL}/auth/login/'
    data = {
        'username': 'restaurant_owner',
        'password': 'restaurant_owner123',
        'employee_id': '001'
    }
    
    response = requests.post(url, json=data)
    print("=== LOGIN TEST ===")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        return response.json().get('access_token')
    return None

def test_profile(token):
    """Test user profile endpoint"""
    if not token:
        print("No token available for profile test")
        return
    
    url = f'{BASE_URL}/auth/profile/'
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.get(url, headers=headers)
    print("\n=== PROFILE TEST ===")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_subscription_plans():
    """Test subscription plans endpoint (public)"""
    url = f'{BASE_URL}/plans/'
    
    response = requests.get(url)
    print("\n=== SUBSCRIPTION PLANS TEST ===")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"Error: {response.text}")

def test_business_categories(token):
    """Test business categories endpoint"""
    if not token:
        print("No token available for categories test")
        return
    
    url = f'{BASE_URL}/categories/'
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.get(url, headers=headers)
    print("\n=== BUSINESS CATEGORIES TEST ===")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_my_shop(token):
    """Test my shop endpoint"""
    if not token:
        print("No token available for my shop test")
        return
    
    url = f'{BASE_URL}/shops/my_shop/'
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.get(url, headers=headers)
    print("\n=== MY SHOP TEST ===")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_subscription_transactions(token):
    """Test subscription transactions endpoint"""
    if not token:
        print("No token available for transactions test")
        return
    
    url = f'{BASE_URL}/transactions/'
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.get(url, headers=headers)
    print("\n=== SUBSCRIPTION TRANSACTIONS TEST ===")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"Error: {response.text}")

def main():
    print("Testing Hotler API Endpoints")
    print("=" * 50)
    
    # Test login and get token
    token = test_login()
    
    # Test other endpoints with authentication
    test_profile(token)
    test_business_categories(token)
    test_my_shop(token)
    test_subscription_transactions(token)
    test_subscription_transactions(token)
    
    # Test public endpoints
    test_subscription_plans()

if __name__ == '__main__':
    main()