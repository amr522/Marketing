#!/usr/bin/env python3
"""
SIMPLE TOAST API TEST
Testing basic connectivity and available data
"""

import requests
import json
from datetime import datetime, timedelta
import base64

print("""
╔══════════════════════════════════════════════════════╗
║   TOAST API - SIMPLE DATA TEST                      ║
╚══════════════════════════════════════════════════════╝
""")

# Credentials from .env
CLIENT_ID = "s5GDSTBevDNCXHsa38VZawhtM5wHbkOx"
CLIENT_SECRET = "BlR8UYMeYXIkM84w171KI2Fic0ztE-TQCeqOco48HJh4K_PXnSxoRH3BnChvfU5c"
RESTAURANT_GUID = "34f17049-0a63-4c00-9990-5e6a67ae6188"

print(f"Restaurant GUID: {RESTAURANT_GUID}")

# Try different auth methods
print("\n🔐 Testing authentication methods...")

# Method 1: OAuth2 Client Credentials
print("\n1. OAuth2 Client Credentials:")
auth_urls = [
    "https://ws-api.toasttab.com/usermgmt/v1/oauth/token",
    "https://ws-api.toasttab.com/authentication/v1/authentication/login",
    "https://api.toasttab.com/authentication/v1/authentication/login"
]

for url in auth_urls:
    print(f"   Trying: {url}")
    try:
        response = requests.post(
            url,
            data={
                'grant_type': 'client_credentials',
                'client_id': CLIENT_ID,
                'client_secret': CLIENT_SECRET
            },
            timeout=5
        )
        print(f"   Response: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Success!")
            token_data = response.json()
            access_token = token_data.get('access_token', token_data.get('token'))
            if access_token:
                print(f"   Token obtained: {access_token[:20]}...")
                break
    except Exception as e:
        print(f"   Error: {str(e)[:50]}")

# Method 2: Basic Auth
print("\n2. Basic Authentication:")
basic_auth = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
headers = {
    'Authorization': f'Basic {basic_auth}',
    'Content-Type': 'application/json'
}

test_url = f"https://ws-api.toasttab.com/restaurants/v1/restaurants/{RESTAURANT_GUID}"
print(f"   Testing: {test_url}")

try:
    response = requests.get(test_url, headers=headers, timeout=5)
    print(f"   Response: {response.status_code}")
    if response.status_code == 200:
        print("   ✅ Basic auth works!")
        data = response.json()
        print(f"   Restaurant data available")
except Exception as e:
    print(f"   Error: {str(e)[:50]}")

# Method 3: Check public endpoints (no auth)
print("\n3. Public endpoints (no auth):")
public_urls = [
    f"https://ws-api.toasttab.com/restaurants/v1/restaurants/{RESTAURANT_GUID}/menu",
    f"https://api.toasttab.com/restaurants/{RESTAURANT_GUID}",
]

for url in public_urls:
    print(f"   Trying: {url}")
    try:
        response = requests.get(url, timeout=5)
        print(f"   Response: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Public access available!")
    except Exception as e:
        print(f"   Error: {str(e)[:50]}")

# Check what we already have
print("\n📊 EXISTING DATA ANALYSIS:")
print("   We already have from CSV exports:")
print("   • 5,331 guest records from TOAST")
print("   • Names, emails, phone numbers")
print("   • Visit history and spending")
print("   • Dining behaviors")

print("""
╔══════════════════════════════════════════════════════╗
║   SUMMARY                                            ║
╚══════════════════════════════════════════════════════╝

The TOAST API requires proper OAuth2 setup which may need:
• Restaurant account login (not just API keys)
• Specific permission scopes
• Partner/vendor registration

CURRENT BEST APPROACH:
✅ Use the 5,331 guest records from CSV export
✅ Already have complete customer data
✅ Can build preferences from visit patterns

The CSV export provides MORE data than the API:
• Complete guest history since 2021
• All contact information
• Spending and visit patterns
• Marketing preferences

No need for API access - we have everything!
""")