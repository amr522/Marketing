#!/usr/bin/env python3
"""
Test TOAST API Access
Checks what endpoints are accessible with current credentials
"""

import requests
import json
import os
from datetime import datetime, timedelta

print("""
╔══════════════════════════════════════════════════════╗
║   TOAST API ACCESS TEST                             ║
╚══════════════════════════════════════════════════════╝
""")

# Load credentials
env_vars = {}
if os.path.exists('.env'):
    with open('.env', 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                env_vars[key] = value

TOAST_API_URL = env_vars.get('TOAST_API_URL', 'https://ws-api.toasttab.com')
TOAST_CLIENT_ID = env_vars.get('TOAST_CLIENT_ID')
TOAST_CLIENT_SECRET = env_vars.get('TOAST_CLIENT_SECRET')
TOAST_RESTAURANT_GUID = env_vars.get('TOAST_RESTAURANT_GUID')

print(f"🏪 Restaurant: 41 Bistro")
print(f"🔑 Restaurant GUID: {TOAST_RESTAURANT_GUID}")
print(f"🌐 API URL: {TOAST_API_URL}")

# Authenticate
print("\n🔐 Authenticating...")
auth_url = f"{TOAST_API_URL}/authentication/v1/authentication/login"
auth_data = {
    'userAccessType': 'TOAST_MACHINE_CLIENT',
    'clientId': TOAST_CLIENT_ID,
    'clientSecret': TOAST_CLIENT_SECRET
}

response = requests.post(auth_url, json=auth_data, headers={'Content-Type': 'application/json'})

if response.status_code != 200:
    print(f"❌ Authentication failed: {response.status_code}")
    exit(1)

auth_response = response.json()
access_token = auth_response.get('token') or auth_response.get('accessToken') or json.dumps(auth_response)

print("✅ Authenticated successfully!")

# Test different header configurations
print("\n🧪 Testing different API configurations...\n")

# Configuration 1: Bearer token with Restaurant GUID in header
headers1 = {
    'Authorization': f'Bearer {access_token}',
    'Toast-Restaurant-External-ID': TOAST_RESTAURANT_GUID,
    'Content-Type': 'application/json'
}

# Configuration 2: Just Bearer token
headers2 = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json'
}

# Configuration 3: Token without Bearer prefix
headers3 = {
    'Authorization': access_token,
    'Toast-Restaurant-External-ID': TOAST_RESTAURANT_GUID,
    'Content-Type': 'application/json'
}

configs = [
    ("With Restaurant GUID header", headers1),
    ("Without Restaurant GUID", headers2),
    ("Token without Bearer", headers3)
]

# Test endpoints
test_endpoints = [
    ('Restaurant Info', f"{TOAST_API_URL}/config/v2/restaurantInfo"),
    ('Orders (with GUID in URL)', f"{TOAST_API_URL}/orders/v2/orders?restaurantGuid={TOAST_RESTAURANT_GUID}"),
    ('Config', f"{TOAST_API_URL}/config/v2/config"),
    ('Restaurant Config', f"{TOAST_API_URL}/restaurants/{TOAST_RESTAURANT_GUID}/config"),
    ('Menus', f"{TOAST_API_URL}/config/v2/menus"),
    ('Labor/Employees', f"{TOAST_API_URL}/labor/v1/employees"),
    ('CRM Customers', f"{TOAST_API_URL}/crm/v1/customers"),
    ('Loyalty', f"{TOAST_API_URL}/loyalty/v1/customers"),
]

best_config = None
accessible_endpoints = []

for config_name, headers in configs:
    print(f"Testing configuration: {config_name}")
    print("-" * 40)
    
    success_count = 0
    for endpoint_name, url in test_endpoints:
        try:
            resp = requests.get(url, headers=headers, timeout=5)
            
            if resp.status_code == 200:
                print(f"  ✅ {endpoint_name}: SUCCESS")
                success_count += 1
                accessible_endpoints.append((endpoint_name, url))
                
                # Try to get some data
                try:
                    data = resp.json()
                    if isinstance(data, list) and len(data) > 0:
                        print(f"     Found {len(data)} items")
                    elif isinstance(data, dict):
                        print(f"     Got response with {len(data)} fields")
                except:
                    pass
                    
            elif resp.status_code == 401:
                print(f"  🔑 {endpoint_name}: Unauthorized")
            elif resp.status_code == 403:
                print(f"  🔒 {endpoint_name}: Forbidden")
            elif resp.status_code == 404:
                print(f"  ❌ {endpoint_name}: Not Found")
            else:
                print(f"  ⚠️ {endpoint_name}: Status {resp.status_code}")
                
        except Exception as e:
            print(f"  ❌ {endpoint_name}: Error - {str(e)[:50]}")
    
    print(f"\n  Success rate: {success_count}/{len(test_endpoints)}\n")
    
    if success_count > 0 and not best_config:
        best_config = (config_name, headers)

print("="*60)
print("📊 SUMMARY")
print("="*60)

if best_config:
    print(f"\n✅ Best configuration: {best_config[0]}")
    print(f"   Accessible endpoints: {len(accessible_endpoints)}")
    
    if accessible_endpoints:
        print("\n📋 Available data sources:")
        for name, url in accessible_endpoints:
            print(f"   • {name}")
else:
    print("\n⚠️ No endpoints accessible with current credentials")

print("\n📝 RECOMMENDATIONS:")
print("""
1. Contact TOAST Support and request:
   - Enable API access for Restaurant GUID: 34f17049-0a63-4c00-9990-5e6a67ae6188
   - Grant permissions for Orders API
   - Grant permissions for CRM/Customer API
   
2. In TOAST Dashboard:
   - Go to Admin → Integrations → API Settings
   - Verify API access is enabled
   - Check permission scopes for your Client ID
   
3. Alternative data sources:
   - Export customer data from TOAST dashboard manually
   - Use TOAST's built-in reporting for sales data
   - Import the CSV files into our system
""")

print("\n💡 For now, you can:")
print("1. Export customer list from TOAST manually")
print("2. Save as customers.csv in this folder")
print("3. Run the marketing automation with that data")