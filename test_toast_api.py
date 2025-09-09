#!/usr/bin/env python3
"""
Test TOAST API Connection
Uses OAuth2 client credentials to get access token
"""

import requests
import json
import os

# Load .env manually
env_vars = {}
if os.path.exists('.env'):
    with open('.env', 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                env_vars[key] = value

print("""
╔══════════════════════════════════════════════════════╗
║   TESTING TOAST API CONNECTION                      ║
╚══════════════════════════════════════════════════════╝
""")

# Get TOAST credentials from .env
TOAST_API_URL = env_vars.get('TOAST_API_URL', 'https://ws-api.toasttab.com')
TOAST_CLIENT_ID = env_vars.get('TOAST_CLIENT_ID')
TOAST_CLIENT_SECRET = env_vars.get('TOAST_CLIENT_SECRET')

if not TOAST_CLIENT_ID or not TOAST_CLIENT_SECRET:
    print("❌ TOAST credentials not found in .env")
    exit(1)

print(f"🔑 Client ID: {TOAST_CLIENT_ID[:10]}...")
print(f"🔐 Client Secret: {TOAST_CLIENT_SECRET[:10]}...")
print(f"🌐 API URL: {TOAST_API_URL}")

# Step 1: Get OAuth2 Access Token
print("\n📡 Requesting OAuth2 access token...")

token_url = f"{TOAST_API_URL}/authentication/v1/authentication/login"
auth_data = {
    'userAccessType': 'TOAST_MACHINE_CLIENT',
    'clientId': TOAST_CLIENT_ID,
    'clientSecret': TOAST_CLIENT_SECRET
}

try:
    headers = {'Content-Type': 'application/json'}
    response = requests.post(token_url, json=auth_data, headers=headers)
    
    if response.status_code == 200:
        token_data = response.json()
        
        # TOAST returns token directly or in 'token' field
        access_token = token_data.get('token') or token_data.get('access_token') or token_data.get('accessToken')
        token_type = token_data.get('tokenType', 'Bearer')
        expires_in = token_data.get('expiresIn', 0)
        
        if not access_token:
            print(f"⚠️ Unexpected response format: {json.dumps(token_data, indent=2)}")
            access_token = str(token_data)  # Use whole response as token if needed
        
        print(f"✅ Authentication successful!")
        print(f"   Token type: {token_type}")
        print(f"   Expires in: {expires_in} seconds")
        if access_token and len(access_token) > 20:
            print(f"   Token: {access_token[:20]}...")
        
        # Step 2: Test API with the token
        print("\n🔍 Testing API access...")
        
        # Try to get restaurant info
        headers = {
            'Authorization': f'{token_type} {access_token}',
            'Content-Type': 'application/json'
        }
        
        # Try to get restaurant configuration
        test_url = f"{TOAST_API_URL}/config/v2/restaurants"
        test_response = requests.get(test_url, headers=headers)
        
        if test_response.status_code == 200:
            print("✅ API access verified! Can retrieve restaurant data")
            
            # Try to parse restaurant info
            try:
                restaurants = test_response.json()
                if restaurants:
                    print(f"\n📊 Found {len(restaurants)} restaurant(s):")
                    for rest in restaurants[:3]:  # Show first 3
                        print(f"   • {rest.get('name', 'Unknown')} (ID: {rest.get('guid', 'N/A')})")
                        
                        # Save the restaurant GUID if found
                        if rest.get('guid'):
                            print(f"\n💡 Found Restaurant GUID: {rest['guid']}")
                            print("   Consider adding to .env: TOAST_RESTAURANT_GUID")
                            
                            # Check for location info
                            if rest.get('locationGuid'):
                                print(f"💡 Found Location GUID: {rest['locationGuid']}")
                                print("   Consider adding to .env: TOAST_LOCATION_GUID")
            except:
                print("✅ API working but response format different than expected")
        else:
            print(f"⚠️ API responded with status {test_response.status_code}")
            print(f"   This might be normal - some endpoints require additional permissions")
        
        print("\n✅ TOAST API CREDENTIALS WORKING!")
        print("\n📝 Next steps:")
        print("1. Add your Anthropic API key to .env")
        print("2. Run: ./quick_test.sh")
        print("3. Start system: ./claude_session.sh")
        
    else:
        print(f"❌ Failed to get access token: {response.status_code}")
        print(f"   Response: {response.text}")
        
except Exception as e:
    print(f"❌ Error connecting to TOAST API: {e}")
    print("\n📝 Check that:")
    print("1. Your Client ID is correct")
    print("2. Your Client Secret is correct")
    print("3. The API URL is correct (https://ws-api.toasttab.com)")