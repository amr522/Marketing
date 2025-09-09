#!/usr/bin/env python3
"""
TEST TOAST API DATA EXTRACTION
See what customer and order data we can get from TOAST
"""

import requests
import json
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   TESTING TOAST API DATA EXTRACTION                 ║
║   Checking available customer & order data          ║
╚══════════════════════════════════════════════════════╝
""")

# TOAST API Configuration
TOAST_BASE_URL = os.getenv('TOAST_API_URL', 'https://ws-api.toasttab.com')
CLIENT_ID = os.getenv('TOAST_CLIENT_ID')
CLIENT_SECRET = os.getenv('TOAST_CLIENT_SECRET')
RESTAURANT_GUID = os.getenv('TOAST_RESTAURANT_GUID')

print(f"\n🔧 Configuration:")
print(f"   Restaurant GUID: {RESTAURANT_GUID}")
print(f"   API URL: {TOAST_BASE_URL}")

# 1. GET ACCESS TOKEN
print("\n🔐 Authenticating with TOAST...")

def get_access_token():
    """Get OAuth2 access token"""
    # TOAST uses a different auth endpoint
    token_url = "https://ws-api.toasttab.com/usermgmt/v1/oauth/token"
    
    data = {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET
    }
    
    try:
        response = requests.post(token_url, data=data)
        if response.status_code == 200:
            token_data = response.json()
            print("   ✅ Authentication successful")
            return token_data.get('access_token')
        else:
            print(f"   ❌ Auth failed: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return None
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None

access_token = get_access_token()

if not access_token:
    print("\n⚠️  Cannot proceed without authentication")
    exit(1)

# Headers for authenticated requests
headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json',
    'Toast-Restaurant-External-ID': RESTAURANT_GUID
}

# 2. TEST AVAILABLE ENDPOINTS
print("\n🔍 Testing TOAST API endpoints...")

endpoints_to_test = [
    {
        'name': 'Restaurant Info',
        'url': f'/restaurants/v1/restaurants/{RESTAURANT_GUID}',
        'description': 'Basic restaurant details'
    },
    {
        'name': 'Recent Orders',
        'url': f'/orders/v2/orders',
        'params': {
            'restaurantGuid': RESTAURANT_GUID,
            'startDate': (datetime.now() - timedelta(days=7)).isoformat(),
            'endDate': datetime.now().isoformat()
        },
        'description': 'Orders from last 7 days'
    },
    {
        'name': 'Menu Items',
        'url': f'/config/v2/menus',
        'params': {'restaurantGuid': RESTAURANT_GUID},
        'description': 'Current menu configuration'
    },
    {
        'name': 'Customers/Guests',
        'url': f'/guests/v1/guests',
        'params': {'restaurantGuid': RESTAURANT_GUID},
        'description': 'Guest profiles and history'
    },
    {
        'name': 'Loyalty Members',
        'url': f'/loyalty/v1/members',
        'params': {'restaurantGuid': RESTAURANT_GUID},
        'description': 'Loyalty program members'
    }
]

available_data = {}

for endpoint in endpoints_to_test:
    print(f"\n📡 Testing: {endpoint['name']}")
    print(f"   Endpoint: {endpoint['url']}")
    
    try:
        full_url = f"{TOAST_BASE_URL}{endpoint['url']}"
        params = endpoint.get('params', {})
        
        response = requests.get(full_url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ SUCCESS - Data available")
            
            # Analyze the response
            if isinstance(data, dict):
                print(f"   📊 Fields available: {', '.join(list(data.keys())[:5])}")
                if 'results' in data:
                    print(f"   📊 Records found: {len(data.get('results', []))}")
            elif isinstance(data, list):
                print(f"   📊 Records found: {len(data)}")
                if data:
                    print(f"   📊 Sample fields: {', '.join(list(data[0].keys())[:5])}")
            
            available_data[endpoint['name']] = {
                'status': 'available',
                'sample': data[:2] if isinstance(data, list) else data
            }
            
        elif response.status_code == 404:
            print(f"   ⚠️  Not found - endpoint may not be enabled")
            available_data[endpoint['name']] = {'status': 'not_found'}
            
        elif response.status_code == 403:
            print(f"   🔒 Access denied - additional permissions needed")
            available_data[endpoint['name']] = {'status': 'forbidden'}
            
        else:
            print(f"   ❌ Error: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            available_data[endpoint['name']] = {
                'status': 'error',
                'code': response.status_code
            }
            
    except requests.exceptions.Timeout:
        print(f"   ⏱️  Timeout - endpoint may be slow")
        available_data[endpoint['name']] = {'status': 'timeout'}
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:100]}")
        available_data[endpoint['name']] = {'status': 'error', 'message': str(e)[:100]}

# 3. TRY TO GET SPECIFIC ORDER DETAILS
print("\n📦 Attempting to get order details...")

# Try to get recent orders with more details
orders_url = f"{TOAST_BASE_URL}/orders/v2/orders"
params = {
    'restaurantGuid': RESTAURANT_GUID,
    'startDate': (datetime.now() - timedelta(days=30)).isoformat(),
    'endDate': datetime.now().isoformat(),
    'pageSize': 10
}

try:
    response = requests.get(orders_url, headers=headers, params=params, timeout=15)
    
    if response.status_code == 200:
        orders_data = response.json()
        
        if isinstance(orders_data, list) and orders_data:
            print(f"   ✅ Found {len(orders_data)} recent orders")
            
            # Analyze first order
            first_order = orders_data[0]
            print("\n   📋 Order data structure:")
            
            for key in list(first_order.keys())[:10]:
                value = first_order[key]
                if isinstance(value, (str, int, float, bool)):
                    print(f"      • {key}: {value}")
                elif isinstance(value, list):
                    print(f"      • {key}: [{len(value)} items]")
                elif isinstance(value, dict):
                    print(f"      • {key}: {{dict with {len(value)} fields}}")
            
            # Check for customer info in orders
            if 'customer' in first_order:
                print("\n   👤 Customer data in order:")
                customer = first_order['customer']
                for key in customer.keys():
                    print(f"      • {key}: {customer[key]}")
            
            # Check for items ordered
            if 'items' in first_order or 'selections' in first_order:
                items_key = 'items' if 'items' in first_order else 'selections'
                items = first_order[items_key]
                print(f"\n   🍽️  Items ordered: {len(items)}")
                if items:
                    print("   Sample items:")
                    for item in items[:3]:
                        if isinstance(item, dict):
                            name = item.get('name', item.get('displayName', 'Unknown'))
                            price = item.get('price', item.get('unitPrice', 0))
                            print(f"      • {name}: ${price}")
        else:
            print("   ⚠️  No recent orders found")
            
    else:
        print(f"   ❌ Could not fetch orders: {response.status_code}")
        
except Exception as e:
    print(f"   ❌ Error fetching orders: {e}")

# 4. SAVE TEST RESULTS
print("\n💾 Saving test results...")

test_results = {
    'timestamp': datetime.now().isoformat(),
    'restaurant_guid': RESTAURANT_GUID,
    'endpoints_tested': len(endpoints_to_test),
    'available_endpoints': sum(1 for v in available_data.values() if v['status'] == 'available'),
    'data_availability': available_data
}

with open('toast_api_test_results.json', 'w') as f:
    json.dump(test_results, f, indent=2, default=str)

print("   ✅ Results saved to toast_api_test_results.json")

# 5. SUMMARY
print(f"""
╔══════════════════════════════════════════════════════╗
║   TOAST API TEST RESULTS                            ║
╚══════════════════════════════════════════════════════╝

📊 DATA AVAILABILITY:
""")

for name, result in available_data.items():
    status = result['status']
    if status == 'available':
        emoji = '✅'
    elif status == 'forbidden':
        emoji = '🔒'
    elif status == 'not_found':
        emoji = '⚠️'
    else:
        emoji = '❌'
    
    print(f"   {emoji} {name}: {status}")

print(f"""
🎯 WHAT WE CAN EXTRACT:
   • Basic restaurant information
   • Recent order GUIDs (limited details)
   • Potentially menu configuration
   • Limited customer data through orders

📝 LIMITATIONS:
   • Guest profiles may require additional permissions
   • Order details are limited
   • Customer preferences not directly available
   • Need to build profiles from order history

💡 RECOMMENDATION:
   Continue using the CSV export (5,331 guests) as primary source
   Supplement with order history for preferences
   Build item popularity metrics from orders
""")

print("\n✅ TOAST API test complete!")