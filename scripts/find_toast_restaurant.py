#!/usr/bin/env python3
"""
Find TOAST Restaurant GUID
Searches for restaurant information using the API
"""

import requests
import json
import os

print("""
╔══════════════════════════════════════════════════════╗
║   FINDING YOUR TOAST RESTAURANT GUID                ║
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
    print(f"❌ Authentication failed: {response.status_code}")
    exit(1)

auth_response = response.json()
access_token = auth_response.get('token') or auth_response.get('accessToken') or json.dumps(auth_response)

print("✅ Authenticated successfully!")

headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json'
}

# Try different endpoints to find restaurant info
print("\n🔍 Searching for restaurant information...\n")

# Method 1: Try partner/restaurant endpoint
print("Method 1: Checking partner restaurants...")
try:
    url = f"{TOAST_API_URL}/partners/v1/restaurants"
    resp = requests.get(url, headers=headers)
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Response: {json.dumps(data, indent=2)[:500]}")
except Exception as e:
    print(f"   Error: {e}")

# Method 2: Try management groups
print("\nMethod 2: Checking management groups...")
try:
    url = f"{TOAST_API_URL}/management/v1/groups"
    resp = requests.get(url, headers=headers)
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Response: {json.dumps(data, indent=2)[:500]}")
except Exception as e:
    print(f"   Error: {e}")

# Method 3: Try config endpoint without restaurant ID
print("\nMethod 3: Checking config...")
try:
    url = f"{TOAST_API_URL}/config/v1/config"
    resp = requests.get(url, headers=headers)
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Response: {json.dumps(data, indent=2)[:500]}")
except Exception as e:
    print(f"   Error: {e}")

# Method 4: Try restaurants endpoint
print("\nMethod 4: Checking restaurants list...")
try:
    url = f"{TOAST_API_URL}/restaurants/v1/restaurants"
    resp = requests.get(url, headers=headers)
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Response: {json.dumps(data, indent=2)[:500]}")
except Exception as e:
    print(f"   Error: {e}")

# Method 5: Try getting restaurant from token info
print("\nMethod 5: Checking token information...")
try:
    # Sometimes the token itself contains restaurant info
    import base64
    
    if access_token and '.' in access_token:
        # JWT tokens have 3 parts separated by dots
        parts = access_token.split('.')
        if len(parts) >= 2:
            # Decode the payload (second part)
            payload = parts[1]
            # Add padding if needed
            padding = 4 - len(payload) % 4
            if padding != 4:
                payload += '=' * padding
            
            decoded = base64.b64decode(payload)
            token_data = json.loads(decoded)
            print(f"   Token payload: {json.dumps(token_data, indent=2)[:500]}")
            
            # Look for restaurant info in token
            if 'restaurantGuid' in token_data:
                print(f"\n✅ FOUND Restaurant GUID in token: {token_data['restaurantGuid']}")
            if 'locationGuid' in token_data:
                print(f"✅ FOUND Location GUID in token: {token_data['locationGuid']}")
except Exception as e:
    print(f"   Could not decode token: {e}")

print("\n" + "="*60)
print("📝 NEXT STEPS")
print("="*60)

print("""
If no Restaurant GUID was found above, you need to:

1. Login to TOAST Dashboard:
   https://www.toasttab.com/login
   
2. Go to Admin → Restaurant Info
   
3. Look for your Restaurant ID or GUID
   (Format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
   
4. Also get your Location ID if you have multiple locations

5. Add them to your .env file:
   TOAST_RESTAURANT_GUID=your-guid-here
   TOAST_LOCATION_ID=your-location-id-here

Alternative: Contact TOAST Support
- Ask them for your Restaurant GUID
- Request API access to be enabled
- Verify your client credentials have proper permissions
""")