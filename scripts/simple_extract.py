#!/usr/bin/env python3
"""
Simple Manual Credential Extraction Helper
Provides JavaScript snippets to run in Chrome DevTools Console
"""

import os
import json
import time

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO MANUAL CREDENTIAL EXTRACTOR            ║
║   Follow these steps to extract credentials        ║
╚══════════════════════════════════════════════════════╝
""")

print("""
📋 INSTRUCTIONS:
1. Open Chrome and make sure you're logged into each platform
2. For each platform below, I'll give you:
   - The URL to visit
   - JavaScript code to run in Chrome DevTools Console
3. Copy the output and paste it back here

Press ENTER when ready to start...
""")
input()

credentials = {}

# TOAST extraction
print("\n" + "="*60)
print("1️⃣ TOAST POS CREDENTIALS")
print("="*60)
print("""
STEP 1: Open this URL in Chrome:
https://www.toasttab.com/restaurants/admin/integrations/api-settings

STEP 2: Once page loads, right-click → Inspect → Console tab

STEP 3: Paste this JavaScript and press ENTER:
""")

toast_js = """
// TOAST Credential Extractor
(() => {
    let result = {};
    
    // Try to find API token
    let tokenElements = document.querySelectorAll('*');
    for(let elem of tokenElements) {
        if(elem.textContent && elem.textContent.includes('eyJ')) {
            let match = elem.textContent.match(/(eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+)/);
            if(match) {
                result.token = match[1];
                break;
            }
        }
    }
    
    // Find GUID
    let guidText = document.body.textContent;
    let guidMatch = guidText.match(/([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})/i);
    if(guidMatch) result.guid = guidMatch[1];
    
    // Find Location ID (might be same format as GUID)
    let locMatch = guidText.match(/location[^a-f0-9]*([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})/i);
    if(locMatch) result.locationId = locMatch[1];
    
    console.log('TOAST_CREDENTIALS:', JSON.stringify(result, null, 2));
    return result;
})();
"""

print("```javascript")
print(toast_js)
print("```")

print("\nSTEP 4: Copy the output that starts with TOAST_CREDENTIALS and paste it here:")
toast_input = input("Paste TOAST output (or press ENTER to skip): ").strip()

if toast_input and 'TOAST_CREDENTIALS' in toast_input:
    try:
        json_str = toast_input.split('TOAST_CREDENTIALS:')[1].strip()
        toast_data = json.loads(json_str)
        if toast_data.get('token'):
            credentials['TOAST_API_TOKEN'] = toast_data['token']
        if toast_data.get('guid'):
            credentials['TOAST_RESTAURANT_GUID'] = toast_data['guid']
        if toast_data.get('locationId'):
            credentials['TOAST_LOCATION_ID'] = toast_data['locationId']
        print("✅ TOAST credentials captured!")
    except:
        print("⚠️ Could not parse TOAST output")

# Google Business extraction
print("\n" + "="*60)
print("2️⃣ GOOGLE BUSINESS CREDENTIALS")
print("="*60)
print("""
STEP 1: Open this URL in Chrome:
https://business.google.com/locations

STEP 2: Look at the URL - you'll see something like:
/accounts/123456789/locations

STEP 3: Copy the account number (123456789) and paste it here:
""")

google_account = input("Google Business Account ID: ").strip()
if google_account:
    credentials['GOOGLE_BUSINESS_ACCOUNT_ID'] = google_account

print("""
STEP 4: Now click on "41 Bistro" in the locations list

STEP 5: The URL will change to something like:
/locations/987654321

STEP 6: Copy the location number (987654321) and paste it here:
""")

google_location = input("Google Business Location ID: ").strip()
if google_location:
    credentials['GOOGLE_BUSINESS_LOCATION_ID'] = google_location

if google_account and google_location:
    print("✅ Google Business credentials captured!")

# OpenTable extraction
print("\n" + "="*60)
print("3️⃣ OPENTABLE CREDENTIALS")
print("="*60)
print("""
STEP 1: Open this URL in Chrome:
https://restaurant.opentable.com/v2/marketing/tools

STEP 2: Look for "API Access" section or button and click it

STEP 3: If you see an API key (usually looks like: xxxx-xxxx-xxxx-xxxx)
        Copy and paste it here:
""")

opentable_key = input("OpenTable API Key (or press ENTER if not visible): ").strip()
if opentable_key:
    credentials['OPENTABLE_API_KEY'] = opentable_key
    credentials['OPENTABLE_RESTAURANT_ID'] = '41-bistro-fort-myers'
    print("✅ OpenTable credentials captured!")

# RESY extraction
print("\n" + "="*60)
print("4️⃣ RESY CREDENTIALS")
print("="*60)
print("""
STEP 1: Open this URL in Chrome:
https://resy.com/manager/venues

STEP 2: Click on "41 Bistro"

STEP 3: Look at the URL - it should show something like:
/venue/1234

STEP 4: Copy the venue number (1234) and paste it here:
""")

resy_venue = input("RESY Venue ID: ").strip()
if resy_venue:
    credentials['RESY_VENUE_ID'] = resy_venue
    print("✅ RESY credentials captured!")

# Summary and update .env
print("\n" + "="*60)
print("📊 EXTRACTION SUMMARY")
print("="*60)

if credentials:
    print(f"\n✅ Successfully captured {len(credentials)} credentials:")
    for key, value in credentials.items():
        if len(str(value)) > 20:
            masked = str(value)[:10] + "..." + str(value)[-6:]
        else:
            masked = str(value)
        print(f"   • {key}: {masked}")
    
    # Update .env file
    print("\n📝 Updating .env file...")
    
    # Read existing .env
    existing_env = {}
    if os.path.exists('.env'):
        with open('.env', 'r') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    existing_env[key] = value
    
    # Update with new values
    existing_env.update(credentials)
    
    # Write updated .env
    with open('.env', 'w') as f:
        f.write("# 41 BISTRO CREDENTIALS\n")
        f.write(f"# Manually extracted: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("# CORE APIS\n")
        f.write(f"ANTHROPIC_API_KEY={existing_env.get('ANTHROPIC_API_KEY', 'MISSING_PLEASE_ADD')}\n")
        f.write(f"BREVO_API_KEY={existing_env.get('BREVO_API_KEY', '')}\n")
        f.write(f"BREVO_SENDER_EMAIL=chef@41bistro.com\n\n")
        
        f.write("# TOAST POS\n")
        f.write(f"TOAST_API_TOKEN={existing_env.get('TOAST_API_TOKEN', 'TO_BE_EXTRACTED')}\n")
        f.write(f"TOAST_RESTAURANT_GUID={existing_env.get('TOAST_RESTAURANT_GUID', 'TO_BE_EXTRACTED')}\n")
        f.write(f"TOAST_LOCATION_ID={existing_env.get('TOAST_LOCATION_ID', 'TO_BE_EXTRACTED')}\n\n")
        
        f.write("# OPENTABLE\n")
        f.write(f"OPENTABLE_API_KEY={existing_env.get('OPENTABLE_API_KEY', 'TO_BE_EXTRACTED')}\n")
        f.write(f"OPENTABLE_RESTAURANT_ID={existing_env.get('OPENTABLE_RESTAURANT_ID', '41-bistro-fort-myers')}\n\n")
        
        f.write("# GOOGLE BUSINESS\n")
        f.write(f"GOOGLE_BUSINESS_ACCOUNT_ID={existing_env.get('GOOGLE_BUSINESS_ACCOUNT_ID', 'TO_BE_EXTRACTED')}\n")
        f.write(f"GOOGLE_BUSINESS_LOCATION_ID={existing_env.get('GOOGLE_BUSINESS_LOCATION_ID', 'TO_BE_EXTRACTED')}\n\n")
        
        f.write("# RESY\n")
        f.write(f"RESY_VENUE_ID={existing_env.get('RESY_VENUE_ID', 'TO_BE_EXTRACTED')}\n\n")
        
        f.write("# APPLE MAPS\n")
        f.write(f"APPLE_PLACE_ID={existing_env.get('APPLE_PLACE_ID', 'TO_BE_EXTRACTED')}\n\n")
        
        f.write("# SOCIAL MEDIA\n")
        f.write(f"FACEBOOK_PAGE_ID={existing_env.get('FACEBOOK_PAGE_ID', 'TO_BE_EXTRACTED')}\n")
        f.write(f"INSTAGRAM_ACCOUNT_ID={existing_env.get('INSTAGRAM_ACCOUNT_ID', 'TO_BE_EXTRACTED')}\n\n")
        
        f.write("# BUSINESS INFO\n")
        f.write("BUSINESS_EMAIL=chef@41bistro.com\n")
        f.write("BUSINESS_HOURS=11:00 AM - 10:00 PM\n")
        f.write("RESTAURANT_NAME=41 Bistro\n")
        f.write("RESTAURANT_ADDRESS=19050 S Tamiami Trail, Fort Myers, FL 33908\n")
        f.write("RESTAURANT_PHONE=(239) 672-7173\n\n")
        
        f.write("# LOCAL SETUP\n")
        f.write("DATABASE_HOST=localhost\n")
        f.write("DATABASE_NAME=bistro_marketing\n")
        f.write("DATABASE_USER=postgres\n")
        f.write("DATABASE_PASSWORD=\n")
        f.write("OLLAMA_HOST=localhost:11434\n")
    
    print("✅ .env file updated successfully!")
else:
    print("\n⚠️ No credentials captured")

print("\n📝 Next steps:")
print("1. Add your Anthropic API key to .env")
print("2. Run: ./quick_test.sh to verify everything")
print("3. Start the autonomous system: ./claude_session.sh")