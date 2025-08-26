import requests
import json

# Test the new APIs
BASE_URL = "http://127.0.0.1:8000"

def test_api_endpoints():
    """Test if the new API endpoints are accessible"""
    
    # Test room endpoints (should require authentication)
    endpoints_to_test = [
        "/api/rooms/categories/",
        "/api/rooms/amenities/", 
        "/api/rooms/rooms/",
        "/api/rooms/guests/",
        "/api/rooms/bookings/",
        "/api/restaurant/categories/",
        "/api/restaurant/items/",
        "/api/restaurant/tables/",
        "/api/restaurant/orders/",
    ]
    
    print("Testing API endpoints...")
    print("=" * 50)
    
    for endpoint in endpoints_to_test:
        try:
            url = BASE_URL + endpoint
            response = requests.get(url, timeout=5)
            
            if response.status_code == 401:
                status = "✅ Authentication Required (Expected)"
            elif response.status_code == 200:
                status = "✅ Accessible"
            else:
                status = f"❓ Status: {response.status_code}"
                
            print(f"{endpoint:<35} - {status}")
            
        except requests.exceptions.ConnectionError:
            print(f"{endpoint:<35} - ❌ Connection Error (Server not running?)")
        except Exception as e:
            print(f"{endpoint:<35} - ❌ Error: {str(e)}")
    
    print("=" * 50)
    print("✅ API endpoint test completed!")
    print("\nNote: Authentication required (401) is expected for protected endpoints.")

if __name__ == "__main__":
    test_api_endpoints()