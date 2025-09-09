#!/usr/bin/env python3
"""
Find TOAST Customer Database
Searches for customer/guest endpoints in TOAST API
"""

import requests
import json
import os
from datetime import datetime

print("""
╔══════════════════════════════════════════════════════╗
║   FINDING TOAST CUSTOMER DATABASE                   ║
║   Searching for customers since Oct 2021            ║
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

# Authenticate
print("🔐 Authenticating...")
auth_url = f"{TOAST_API_URL}/authentication/v1/authentication/login"
auth_data = {
    'userAccessType': 'TOAST_MACHINE_CLIENT',
    'clientId': TOAST_CLIENT_ID,
    'clientSecret': TOAST_CLIENT_SECRET
}

response = requests.post(auth_url, json=auth_data, headers={'Content-Type': 'application/json'})
if response.status_code != 200:
    print(f"❌ Authentication failed")
    exit(1)

auth_response = response.json()
access_token = auth_response['token']['accessToken']
print("✅ Authenticated successfully!")

headers = {
    'Authorization': f'Bearer {access_token}',
    'Toast-Restaurant-External-ID': TOAST_RESTAURANT_GUID,
    'Content-Type': 'application/json'
}

print("\n🔍 Searching for customer endpoints...\n")

# Try various customer/guest endpoints
customer_endpoints = [
    # CRM endpoints
    ('CRM Customers', f'{TOAST_API_URL}/crm/v1/customers'),
    ('CRM Guests', f'{TOAST_API_URL}/crm/v1/guests'),
    ('CRM Contacts', f'{TOAST_API_URL}/crm/v1/contacts'),
    
    # Loyalty endpoints
    ('Loyalty Members', f'{TOAST_API_URL}/loyalty/v1/customers'),
    ('Loyalty Accounts', f'{TOAST_API_URL}/loyalty/v1/accounts'),
    ('Loyalty Programs', f'{TOAST_API_URL}/loyalty/v1/programs'),
    
    # Guest endpoints
    ('Guest Database', f'{TOAST_API_URL}/guests/v1/guests'),
    ('Guest Profiles', f'{TOAST_API_URL}/guests/v1/profiles'),
    ('Guest PI', f'{TOAST_API_URL}/guest/pi/v1/guests'),
    
    # Customer endpoints
    ('Customers V1', f'{TOAST_API_URL}/customers/v1/customers'),
    ('Customers V2', f'{TOAST_API_URL}/customers/v2/customers'),
    ('Customer Database', f'{TOAST_API_URL}/customers/v1/database'),
    
    # Marketing endpoints
    ('Marketing Contacts', f'{TOAST_API_URL}/marketing/v1/contacts'),
    ('Marketing Lists', f'{TOAST_API_URL}/marketing/v1/lists'),
    
    # Reservation endpoints
    ('Reservation Guests', f'{TOAST_API_URL}/reservations/v1/guests'),
    
    # Labor (employees who might also be customers)
    ('Employees', f'{TOAST_API_URL}/labor/v1/employees'),
]

found_endpoints = []
total_customers = 0

for name, url in customer_endpoints:
    try:
        # Try with restaurant GUID in URL
        url_with_guid = url
        if '{restaurantGuid}' in url:
            url_with_guid = url.replace('{restaurantGuid}', TOAST_RESTAURANT_GUID)
        
        # Add pagination parameters
        params = {
            'pageSize': 100,
            'page': 1
        }
        
        resp = requests.get(url_with_guid, headers=headers, params=params, timeout=5)
        
        if resp.status_code == 200:
            print(f"✅ {name}: FOUND!")
            data = resp.json()
            
            # Try to determine data structure
            if isinstance(data, list):
                print(f"   → Found {len(data)} records")
                total_customers += len(data)
                found_endpoints.append((name, url, len(data)))
                
                # Show sample record
                if data and len(data) > 0:
                    sample = data[0]
                    if isinstance(sample, dict):
                        print(f"   → Fields: {', '.join(list(sample.keys())[:5])}")
                        
                        # Look for customer info
                        if 'email' in sample:
                            print(f"   → Sample email: {sample.get('email', 'N/A')}")
                        if 'firstName' in sample or 'first_name' in sample:
                            fname = sample.get('firstName') or sample.get('first_name')
                            print(f"   → Sample name: {fname}")
                            
            elif isinstance(data, dict):
                # Check if it's paginated
                if 'results' in data or 'data' in data or 'items' in data:
                    results = data.get('results') or data.get('data') or data.get('items', [])
                    print(f"   → Found {len(results)} records (paginated)")
                    total_customers += len(results)
                    found_endpoints.append((name, url, len(results)))
                    
                    if 'totalCount' in data or 'total' in data:
                        total = data.get('totalCount') or data.get('total')
                        print(f"   → Total available: {total}")
                else:
                    print(f"   → Response has {len(data)} fields")
                    
        elif resp.status_code == 404:
            print(f"❌ {name}: Not found")
        elif resp.status_code == 401:
            print(f"🔒 {name}: Unauthorized")
        elif resp.status_code == 403:
            print(f"🚫 {name}: Forbidden")
        else:
            print(f"⚠️ {name}: Status {resp.status_code}")
            
    except requests.exceptions.Timeout:
        print(f"⏱️ {name}: Timeout")
    except Exception as e:
        print(f"❌ {name}: {str(e)[:50]}")

print("\n" + "="*60)
print("📊 CUSTOMER DATABASE SEARCH RESULTS")
print("="*60)

if found_endpoints:
    print(f"\n✅ Found {len(found_endpoints)} customer endpoints:")
    for name, url, count in found_endpoints:
        print(f"   • {name}: {count} records")
    print(f"\n   Total customers found: {total_customers}")
    
    # Try to get more data from the best endpoint
    if found_endpoints:
        best_endpoint = max(found_endpoints, key=lambda x: x[2])
        print(f"\n🎯 Best endpoint: {best_endpoint[0]} with {best_endpoint[2]} records")
        print(f"   URL: {best_endpoint[1]}")
        
        # Try to get all pages
        print("\n📥 Attempting to fetch all customer records...")
        all_customers = []
        page = 1
        url = best_endpoint[1]
        
        while page <= 5:  # Limit to 5 pages for testing
            params = {'pageSize': 100, 'page': page}
            try:
                resp = requests.get(url, headers=headers, params=params, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    
                    if isinstance(data, list):
                        if not data:
                            break
                        all_customers.extend(data)
                        print(f"   Page {page}: Got {len(data)} customers")
                        page += 1
                    elif isinstance(data, dict):
                        results = data.get('results') or data.get('data') or data.get('items', [])
                        if not results:
                            break
                        all_customers.extend(results)
                        print(f"   Page {page}: Got {len(results)} customers")
                        
                        # Check if there are more pages
                        if 'hasMore' in data and not data['hasMore']:
                            break
                        if 'nextPage' in data and not data['nextPage']:
                            break
                        page += 1
                    else:
                        break
                else:
                    break
            except:
                break
        
        if all_customers:
            print(f"\n✅ Successfully retrieved {len(all_customers)} customer records!")
            
            # Save to file
            with open('toast_customers_full.json', 'w') as f:
                json.dump(all_customers, f, indent=2)
            print("   → Saved to toast_customers_full.json")
            
            # Analyze customer data
            emails = 0
            phones = 0
            names = 0
            
            for customer in all_customers:
                if isinstance(customer, dict):
                    if customer.get('email'):
                        emails += 1
                    if customer.get('phone') or customer.get('phoneNumber'):
                        phones += 1
                    if customer.get('firstName') or customer.get('first_name') or customer.get('name'):
                        names += 1
            
            print(f"\n📈 Customer Data Quality:")
            print(f"   • With emails: {emails}/{len(all_customers)} ({emails*100//len(all_customers)}%)")
            print(f"   • With phones: {phones}/{len(all_customers)} ({phones*100//len(all_customers)}%)")
            print(f"   • With names: {names}/{len(all_customers)} ({names*100//len(all_customers)}%)")
            
else:
    print("\n⚠️ No customer endpoints found with current permissions")
    print("\n💡 Alternative: Check these TOAST Dashboard locations:")
    print("   1. Reports → Guest Database")
    print("   2. Marketing → Contact Lists")
    print("   3. Loyalty → Member Database")
    print("   4. CRM → Customer Management")
    print("\n📝 You may need to:")
    print("   • Enable CRM/Marketing features in TOAST")
    print("   • Request additional API permissions")
    print("   • Export customers manually from dashboard")