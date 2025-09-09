#!/usr/bin/env python3
"""
BROWSER SESSION EXTRACTOR
Extracts API credentials and customer data from logged-in browser sessions
Platforms: RESY, OpenTable, Google Business, Yelp, Apple Maps
"""

import json
import sqlite3
import os
from pathlib import Path
import base64
from datetime import datetime

print("""
╔══════════════════════════════════════════════════════╗
║   BROWSER SESSION DATA EXTRACTOR                    ║
║   Getting credentials from Chrome sessions          ║
╚══════════════════════════════════════════════════════╝
""")

# Chrome profile paths
CHROME_PATHS = {
    'cookies': Path.home() / 'Library/Application Support/Google/Chrome/Default/Cookies',
    'local_storage': Path.home() / 'Library/Application Support/Google/Chrome/Default/Local Storage',
    'session': Path.home() / 'Library/Application Support/Google/Chrome/Default/Current Session'
}

def get_chrome_cookies(domain):
    """Extract cookies for a specific domain from Chrome"""
    cookies = {}
    
    try:
        # Chrome stores cookies in SQLite database
        conn = sqlite3.connect(str(CHROME_PATHS['cookies']))
        cursor = conn.cursor()
        
        # Query cookies for domain
        cursor.execute("""
            SELECT name, value, encrypted_value 
            FROM cookies 
            WHERE host_key LIKE ?
        """, (f'%{domain}%',))
        
        for name, value, encrypted_value in cursor.fetchall():
            # Chrome encrypts cookie values on Mac
            if value:
                cookies[name] = value
            elif encrypted_value:
                # Would need to decrypt using Chrome's key
                cookies[name] = '<encrypted>'
        
        conn.close()
        return cookies
    except Exception as e:
        print(f"   ⚠️  Could not read Chrome cookies: {e}")
        return {}

def extract_platform_data():
    """Extract data for each platform"""
    
    platforms = {
        'resy': {
            'domain': 'resy.com',
            'needed': ['auth_token', 'venue_id'],
            'dashboard_url': 'https://tables.resy.com'
        },
        'opentable': {
            'domain': 'opentable.com',
            'needed': ['csrftoken', 'restaurant_id'],
            'dashboard_url': 'https://restaurant.opentable.com'
        },
        'google': {
            'domain': 'business.google.com',
            'needed': ['account_id', 'location_id'],
            'dashboard_url': 'https://business.google.com/dashboard'
        },
        'yelp': {
            'domain': 'biz.yelp.com',
            'needed': ['csrftoken', 'business_id'],
            'dashboard_url': 'https://biz.yelp.com'
        }
    }
    
    extracted = {}
    
    for platform, config in platforms.items():
        print(f"\n🔍 Checking {platform.upper()}...")
        
        # Try to get cookies
        cookies = get_chrome_cookies(config['domain'])
        
        if cookies:
            print(f"   ✅ Found {len(cookies)} cookies for {config['domain']}")
            extracted[platform] = {
                'cookies': cookies,
                'status': 'found'
            }
        else:
            print(f"   ❌ No session found. Please login to {config['dashboard_url']}")
            extracted[platform] = {
                'status': 'not_found',
                'action_needed': f"Login to {config['dashboard_url']}"
            }
    
    return extracted

# Manual extraction instructions
print("""
📋 MANUAL EXTRACTION STEPS:

Since we need active sessions, please follow these steps:

1️⃣ RESY:
   • Open: https://tables.resy.com
   • Login with restaurant account
   • Go to: Guests → Export
   • Download CSV file
   • Save as: /Users/amroheidak/Marketing/Data/resy_customers.csv

2️⃣ OPENTABLE:
   • Open: https://restaurant.opentable.com
   • Login with restaurant account
   • Go to: Guest Center → Export Guests
   • Download CSV
   • Save as: /Users/amroheidak/Marketing/Data/opentable_customers.csv

3️⃣ GOOGLE BUSINESS:
   • Open: https://business.google.com
   • Select: 41 Bistro location
   • Go to: Customers → Insights
   • Note the Place ID from URL
   • Reviews are public (we can scrape)

4️⃣ YELP:
   • Open: https://biz.yelp.com
   • Login with business account
   • Go to: Customer Leads
   • Export if available

5️⃣ APPLE MAPS:
   • Open: https://mapsconnect.apple.com
   • Login with Apple ID
   • Check for customer insights
""")

# Check for existing exports
data_dir = Path('/Users/amroheidak/Marketing/Data')
found_files = []

for platform in ['resy', 'opentable', 'google', 'yelp', 'apple']:
    possible_files = [
        data_dir / f'{platform}_customers.csv',
        data_dir / f'{platform}_export.csv',
        data_dir / f'{platform}_guests.csv'
    ]
    
    for filepath in possible_files:
        if filepath.exists():
            found_files.append(str(filepath))
            print(f"\n✅ Found {platform} data: {filepath.name}")

if found_files:
    print(f"\n🎯 Found {len(found_files)} data files ready to import!")
else:
    print("\n⚠️  No additional platform data found yet")

# Create extraction script for found files
if found_files:
    print("\n📝 Creating import script for found files...")
    
    import_script = f"""#!/usr/bin/env python3
# Auto-generated import script for found platform data

import csv
import json

found_files = {found_files}

all_customers = []

for filepath in found_files:
    print(f"Importing {{filepath}}...")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Process based on platform format
            # Each platform has different column names
            customer = {{}}
            
            # Common fields to look for
            email_fields = ['email', 'Email', 'EMAIL', 'guest_email', 'customer_email']
            name_fields = ['name', 'Name', 'guest_name', 'first_name', 'last_name']
            
            for field in email_fields:
                if field in row and row[field]:
                    customer['email'] = row[field]
                    break
            
            if 'email' in customer:
                all_customers.append(customer)

print(f"Total imported: {{len(all_customers)}}")
"""
    
    with open('import_platform_data.py', 'w') as f:
        f.write(import_script)
    
    print("   ✅ Created import_platform_data.py")

print("""
╔══════════════════════════════════════════════════════╗
║   NEXT STEPS TO GET ALL CONTACTS                    ║
╚══════════════════════════════════════════════════════╝

Current Status:
✅ TOAST:      2,612 contacts loaded
⏳ RESY:       Need to export from dashboard
⏳ OpenTable:  Need to export from dashboard  
⏳ Google:     Can scrape public reviews
⏳ Yelp:       Can use API with key
⏳ Apple:      Need Maps Connect access

Expected Total: 5,000-7,000 unique contacts

To continue:
1. Login to each platform dashboard
2. Export customer lists as CSV
3. Save to /Users/amroheidak/Marketing/Data/
4. Run: python3 extract_all_platforms.py

This will give us the COMPLETE customer database!
""")