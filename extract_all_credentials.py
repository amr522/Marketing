#!/usr/bin/env python3
"""
COMPREHENSIVE CREDENTIAL EXTRACTOR
Extracts all API credentials from Chrome logged-in sessions
"""

import os
import json
import time
import re
from pathlib import Path

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO CREDENTIAL EXTRACTOR                    ║
║   Extracting from logged-in Chrome sessions         ║
╚══════════════════════════════════════════════════════╝
""")

# JavaScript to extract credentials from each platform
extraction_scripts = {
    "TOAST": {
        "url": "https://www.toasttab.com",
        "script": """
        // Try multiple methods to get TOAST credentials
        let creds = {};
        
        // Method 1: Check localStorage
        creds.token = localStorage.getItem('toast_api_token') || 
                     localStorage.getItem('access_token') ||
                     localStorage.getItem('authToken');
        
        // Method 2: Check sessionStorage
        if (!creds.token) {
            creds.token = sessionStorage.getItem('toast_api_token') || 
                         sessionStorage.getItem('access_token');
        }
        
        // Method 3: Check cookies via document
        if (!creds.token && document.cookie) {
            const match = document.cookie.match(/(?:^|;)\\s*token=([^;]+)/);
            if (match) creds.token = match[1];
        }
        
        // Method 4: Check window object
        if (window.__TOAST_CONFIG__) {
            creds.guid = window.__TOAST_CONFIG__.restaurantGuid;
            creds.locationId = window.__TOAST_CONFIG__.locationId;
        }
        
        // Method 5: Extract from page content
        const pageText = document.body.innerText;
        const guidMatch = pageText.match(/Restaurant GUID[:\\s]+([a-f0-9-]+)/i);
        if (guidMatch) creds.guid = guidMatch[1];
        
        // Method 6: Check API calls in Network tab (would need DevTools API)
        // This requires Chrome extension permissions
        
        return JSON.stringify(creds);
        """
    },
    
    "OPENTABLE": {
        "url": "https://restaurant.opentable.com",
        "script": """
        let creds = {};
        
        // Check for API key in various places
        creds.apiKey = localStorage.getItem('ot_api_key') ||
                      sessionStorage.getItem('api_key');
        
        // Extract restaurant ID from URL or page
        const urlMatch = window.location.href.match(/restaurant\\/([^/]+)/);
        if (urlMatch) creds.restaurantId = urlMatch[1];
        
        // Check for restaurant info in page
        if (window.__INITIAL_STATE__) {
            creds.restaurantId = window.__INITIAL_STATE__.restaurant?.slug || 
                                window.__INITIAL_STATE__.restaurant?.id;
        }
        
        // Look for restaurant name in page
        const nameElement = document.querySelector('[data-restaurant-name]');
        if (nameElement) {
            const name = nameElement.getAttribute('data-restaurant-name');
            if (name && name.includes('41') && name.includes('Bistro')) {
                creds.restaurantId = '41-bistro-fort-myers';
            }
        }
        
        return JSON.stringify(creds);
        """
    },
    
    "GOOGLE_BUSINESS": {
        "url": "https://business.google.com",
        "script": """
        let creds = {};
        
        // Extract account ID from URL
        const accountMatch = window.location.href.match(/accounts\\/([0-9]+)/);
        if (accountMatch) creds.accountId = accountMatch[1];
        
        // Extract location ID
        const locationMatch = window.location.href.match(/locations\\/([0-9]+)/);
        if (locationMatch) creds.locationId = locationMatch[1];
        
        // Try to get from page data
        if (window.GBP_DATA) {
            creds.accountId = window.GBP_DATA.accountId;
            creds.locationId = window.GBP_DATA.locationId;
        }
        
        // Look for business name to confirm
        const businessName = document.querySelector('[aria-label*="41 Bistro"]') ||
                           document.querySelector('[title*="41 Bistro"]');
        if (businessName) creds.confirmed = true;
        
        return JSON.stringify(creds);
        """
    },
    
    "APPLE_BUSINESS": {
        "url": "https://mapsconnect.apple.com",
        "script": """
        let creds = {};
        
        // Extract Apple Maps business ID
        creds.placeId = localStorage.getItem('apple_place_id') ||
                       sessionStorage.getItem('place_id');
        
        // Look in URL
        const placeMatch = window.location.href.match(/place\\/([^/]+)/);
        if (placeMatch) creds.placeId = placeMatch[1];
        
        // Check for business info
        const businessInfo = document.querySelector('[data-place-id]');
        if (businessInfo) {
            creds.placeId = businessInfo.getAttribute('data-place-id');
        }
        
        return JSON.stringify(creds);
        """
    },
    
    "INSTAGRAM": {
        "url": "https://business.facebook.com",
        "script": """
        let creds = {};
        
        // Get Facebook Page ID (needed for Instagram)
        const pageIdMatch = window.location.href.match(/page_id=([0-9]+)/);
        if (pageIdMatch) creds.pageId = pageIdMatch[1];
        
        // Check for Instagram account ID
        creds.instagramId = localStorage.getItem('instagram_account_id');
        
        // Look for in page data
        if (window.__BUSINESS_DATA__) {
            creds.pageId = window.__BUSINESS_DATA__.pageId;
            creds.instagramId = window.__BUSINESS_DATA__.instagramAccountId;
        }
        
        return JSON.stringify(creds);
        """
    },
    
    "RESY": {
        "url": "https://resy.com/manager",
        "script": """
        let creds = {};
        
        // Extract venue ID
        creds.venueId = localStorage.getItem('venue_id') ||
                       sessionStorage.getItem('resy_venue_id');
        
        // Check URL
        const venueMatch = window.location.href.match(/venue\\/([0-9]+)/);
        if (venueMatch) creds.venueId = venueMatch[1];
        
        // Check page state
        if (window.__PRELOADED_STATE__) {
            creds.venueId = window.__PRELOADED_STATE__.venue?.id;
            creds.venueName = window.__PRELOADED_STATE__.venue?.name;
        }
        
        // Look for venue info in page
        const venueElement = document.querySelector('[data-venue-id]');
        if (venueElement) {
            creds.venueId = venueElement.getAttribute('data-venue-id');
        }
        
        return JSON.stringify(creds);
        """
    }
}

# Use AppleScript to extract from Chrome
def extract_via_applescript(platform_name, url, script):
    """Use AppleScript to run JavaScript in Chrome"""
    
    applescript = f'''
    tell application "Google Chrome"
        set found_tab to false
        set target_url to "{url}"
        
        -- Look through all windows and tabs
        repeat with w in windows
            repeat with t in tabs of w
                if URL of t contains target_url then
                    set found_tab to true
                    set active tab index of w to index of t
                    set index of w to 1
                    activate
                    
                    -- Execute JavaScript
                    set result to execute t javascript "{script.replace('"', '\\"').replace('\n', ' ')}"
                    return result
                end if
            end repeat
        end repeat
        
        -- If tab not found, open it
        if not found_tab then
            open location target_url
            delay 3
            set result to execute active tab of window 1 javascript "{script.replace('"', '\\"').replace('\n', ' ')}"
            return result
        end if
    end tell
    '''
    
    # Save AppleScript to temp file
    script_file = f"/tmp/extract_{platform_name}.scpt"
    with open(script_file, 'w') as f:
        f.write(applescript)
    
    # Execute AppleScript
    import subprocess
    try:
        result = subprocess.run(
            ['osascript', script_file],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            return json.loads(result.stdout.strip())
        else:
            print(f"   ⚠️ {platform_name}: {result.stderr}")
            return {}
    except Exception as e:
        print(f"   ❌ {platform_name} extraction failed: {e}")
        return {}
    finally:
        # Clean up temp file
        if os.path.exists(script_file):
            os.remove(script_file)

# Extract credentials from each platform
all_credentials = {}

for platform, config in extraction_scripts.items():
    print(f"\n📥 Extracting {platform}...")
    creds = extract_via_applescript(platform, config['url'], config['script'])
    
    if creds and any(creds.values()):
        print(f"   ✅ {platform} credentials found")
        all_credentials.update({
            f"{platform}_{k.upper()}": v 
            for k, v in creds.items() 
            if v and v != 'null' and v != 'undefined'
        })
    else:
        print(f"   ⚠️ {platform} - Please ensure you're logged in")

# Manual extraction helper for complex platforms
print("\n" + "="*50)
print("📋 MANUAL EXTRACTION HELPER")
print("="*50)

print("""
For platforms that need manual extraction:

1. TOAST:
   - Go to: https://www.toasttab.com/restaurants/admin/settings/api
   - Copy the API Token shown
   - Copy the Restaurant GUID

2. OpenTable:
   - Go to: https://restaurant.opentable.com/marketing/api
   - Request API access if not shown
   - Copy the API key when available

3. Google Business:
   - Go to: https://business.google.com/
   - The account ID is in the URL after /accounts/
   - Click on your location to get location ID

4. Instagram/Facebook:
   - Go to: https://business.facebook.com/settings/instagram-accounts
   - Copy the Instagram Account ID
   - Copy the Facebook Page ID
""")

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

# Merge with extracted credentials
existing_env.update(all_credentials)

# Write back to .env
with open('.env', 'w') as f:
    f.write("# 41 BISTRO CREDENTIALS\n")
    f.write(f"# Auto-extracted: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    
    # Core APIs
    f.write("# CORE APIS\n")
    f.write(f"ANTHROPIC_API_KEY={existing_env.get('ANTHROPIC_API_KEY', 'MISSING_PLEASE_ADD')}\n")
    f.write(f"BREVO_API_KEY={existing_env.get('BREVO_API_KEY', '')}\n")
    f.write(f"BREVO_SENDER_EMAIL=chef@41bistro.com\n\n")
    
    # TOAST
    f.write("# TOAST POS\n")
    f.write(f"TOAST_API_TOKEN={existing_env.get('TOAST_TOKEN', existing_env.get('TOAST_API_TOKEN', 'TO_BE_EXTRACTED'))}\n")
    f.write(f"TOAST_RESTAURANT_GUID={existing_env.get('TOAST_GUID', existing_env.get('TOAST_RESTAURANT_GUID', 'TO_BE_EXTRACTED'))}\n")
    f.write(f"TOAST_LOCATION_ID={existing_env.get('TOAST_LOCATIONID', existing_env.get('TOAST_LOCATION_ID', 'TO_BE_EXTRACTED'))}\n\n")
    
    # OpenTable
    f.write("# OPENTABLE\n")
    f.write(f"OPENTABLE_API_KEY={existing_env.get('OPENTABLE_APIKEY', existing_env.get('OPENTABLE_API_KEY', 'TO_BE_EXTRACTED'))}\n")
    f.write(f"OPENTABLE_RESTAURANT_ID={existing_env.get('OPENTABLE_RESTAURANTID', '41-bistro-fort-myers')}\n\n")
    
    # Google Business
    f.write("# GOOGLE BUSINESS\n")
    f.write(f"GOOGLE_BUSINESS_ACCOUNT_ID={existing_env.get('GOOGLE_BUSINESS_ACCOUNTID', existing_env.get('GOOGLE_BUSINESS_ACCOUNT_ID', 'TO_BE_EXTRACTED'))}\n")
    f.write(f"GOOGLE_BUSINESS_LOCATION_ID={existing_env.get('GOOGLE_BUSINESS_LOCATIONID', existing_env.get('GOOGLE_BUSINESS_LOCATION_ID', 'TO_BE_EXTRACTED'))}\n\n")
    
    # RESY
    f.write("# RESY\n")
    f.write(f"RESY_VENUE_ID={existing_env.get('RESY_VENUEID', existing_env.get('RESY_VENUE_ID', 'TO_BE_EXTRACTED'))}\n\n")
    
    # Apple Business
    f.write("# APPLE MAPS\n")
    f.write(f"APPLE_PLACE_ID={existing_env.get('APPLE_BUSINESS_PLACEID', existing_env.get('APPLE_PLACE_ID', 'TO_BE_EXTRACTED'))}\n\n")
    
    # Instagram/Facebook
    f.write("# SOCIAL MEDIA\n")
    f.write(f"FACEBOOK_PAGE_ID={existing_env.get('INSTAGRAM_PAGEID', existing_env.get('FACEBOOK_PAGE_ID', 'TO_BE_EXTRACTED'))}\n")
    f.write(f"INSTAGRAM_ACCOUNT_ID={existing_env.get('INSTAGRAM_INSTAGRAMID', existing_env.get('INSTAGRAM_ACCOUNT_ID', 'TO_BE_EXTRACTED'))}\n\n")
    
    # Business Info
    f.write("# BUSINESS INFO\n")
    f.write("BUSINESS_EMAIL=chef@41bistro.com\n")
    f.write("BUSINESS_HOURS=11:00 AM - 10:00 PM\n")
    f.write("RESTAURANT_NAME=41 Bistro\n")
    f.write("RESTAURANT_ADDRESS=19050 S Tamiami Trail, Fort Myers, FL 33908\n")
    f.write("RESTAURANT_PHONE=(239) 672-7173\n\n")
    
    # Local Setup
    f.write("# LOCAL SETUP\n")
    f.write("DATABASE_HOST=localhost\n")
    f.write("DATABASE_NAME=bistro_marketing\n")
    f.write("DATABASE_USER=postgres\n")
    f.write("DATABASE_PASSWORD=\n")
    f.write("OLLAMA_HOST=localhost:11434\n")

print("\n✅ .env file updated with extracted credentials")

# Summary
print("\n" + "="*50)
print("📊 EXTRACTION SUMMARY")
print("="*50)

extracted_count = len([k for k in all_credentials.keys() if all_credentials[k]])
print(f"\nExtracted {extracted_count} credentials")

if extracted_count > 0:
    print("\n✅ Successfully extracted:")
    for key, value in all_credentials.items():
        if value:
            masked = value[:4] + "***" if len(str(value)) > 4 else "***"
            print(f"   • {key}: {masked}")

still_needed = []
critical_keys = [
    'TOAST_API_TOKEN', 'OPENTABLE_API_KEY', 
    'GOOGLE_BUSINESS_ACCOUNT_ID', 'RESY_VENUE_ID'
]

for key in critical_keys:
    if key not in all_credentials or not all_credentials.get(key):
        if existing_env.get(key) in ['TO_BE_EXTRACTED', 'MISSING_PLEASE_ADD', None]:
            still_needed.append(key)

if still_needed:
    print("\n⚠️ Still need to extract manually:")
    for key in still_needed:
        print(f"   • {key}")
    print("\nFollow the manual instructions above for these platforms")

print("\n✅ Next step: Review .env file and add any missing credentials")
print("Then run: ./quick_test.sh to verify everything is working")