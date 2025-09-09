#!/usr/bin/env python3
"""
Chrome Session Credential Extractor
Uses existing Chrome session to extract API credentials
"""

import os
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO CREDENTIAL EXTRACTOR v2                 ║
║   Using Chrome WebDriver with existing session      ║
╚══════════════════════════════════════════════════════╝
""")

# Chrome profile path for macOS
user_home = os.path.expanduser("~")
chrome_profile = f"{user_home}/Library/Application Support/Google/Chrome"

# Configure Chrome to use existing profile
chrome_options = Options()
chrome_options.add_argument(f"user-data-dir={chrome_profile}")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

# Initialize driver
try:
    driver = webdriver.Chrome(options=chrome_options)
    print("✅ Connected to Chrome with existing session\n")
except Exception as e:
    print(f"❌ Failed to connect to Chrome: {e}")
    print("\n📝 Make sure Chrome is closed before running this script")
    exit(1)

extracted_credentials = {}

def safe_extract(func):
    """Decorator to safely handle extraction errors"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"   ⚠️ Extraction failed: {e}")
            return None
    return wrapper

@safe_extract
def extract_toast():
    """Extract TOAST POS credentials"""
    print("📥 Extracting TOAST credentials...")
    driver.get("https://www.toasttab.com/restaurants/admin/integrations/api-settings")
    time.sleep(3)
    
    creds = {}
    
    # Try to find API token
    try:
        # Look for API token in various possible locations
        token_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'API Token')]/following-sibling::*")
        if token_elements:
            creds['TOAST_API_TOKEN'] = token_elements[0].text.strip()
        
        # Look for input fields with the token
        token_inputs = driver.find_elements(By.CSS_SELECTOR, "input[value*='eyJ']")
        if token_inputs and not creds.get('TOAST_API_TOKEN'):
            creds['TOAST_API_TOKEN'] = token_inputs[0].get_attribute('value')
        
        # Restaurant GUID
        guid_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Restaurant GUID')]/following-sibling::*")
        if guid_elements:
            creds['TOAST_RESTAURANT_GUID'] = guid_elements[0].text.strip()
        
        # Location ID
        location_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Location ID')]/following-sibling::*")
        if location_elements:
            creds['TOAST_LOCATION_ID'] = location_elements[0].text.strip()
        
        # Try to extract from page source
        if not creds.get('TOAST_API_TOKEN'):
            page_source = driver.page_source
            if 'eyJ' in page_source:
                import re
                token_match = re.search(r'(eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+)', page_source)
                if token_match:
                    creds['TOAST_API_TOKEN'] = token_match.group(1)
        
    except Exception as e:
        print(f"   Error extracting TOAST: {e}")
    
    if creds:
        print(f"   ✅ Found {len(creds)} TOAST credentials")
    else:
        print("   ⚠️ Could not extract TOAST credentials - may need manual extraction")
    
    return creds

@safe_extract
def extract_google_business():
    """Extract Google Business credentials"""
    print("\n📥 Extracting Google Business credentials...")
    driver.get("https://business.google.com/locations")
    time.sleep(3)
    
    creds = {}
    
    # Get account ID from URL
    current_url = driver.current_url
    if '/accounts/' in current_url:
        import re
        account_match = re.search(r'/accounts/(\d+)', current_url)
        if account_match:
            creds['GOOGLE_BUSINESS_ACCOUNT_ID'] = account_match.group(1)
    
    # Try to click on 41 Bistro location
    try:
        bistro_links = driver.find_elements(By.XPATH, "//*[contains(text(), '41 Bistro')]")
        if bistro_links:
            bistro_links[0].click()
            time.sleep(2)
            
            # Get location ID from new URL
            current_url = driver.current_url
            location_match = re.search(r'/locations/(\d+)', current_url)
            if location_match:
                creds['GOOGLE_BUSINESS_LOCATION_ID'] = location_match.group(1)
    except:
        pass
    
    if creds:
        print(f"   ✅ Found {len(creds)} Google Business credentials")
    else:
        print("   ⚠️ Could not extract Google Business credentials")
    
    return creds

@safe_extract
def extract_opentable():
    """Extract OpenTable credentials"""
    print("\n📥 Extracting OpenTable credentials...")
    driver.get("https://restaurant.opentable.com/v2/marketing/tools")
    time.sleep(3)
    
    creds = {}
    creds['OPENTABLE_RESTAURANT_ID'] = '41-bistro-fort-myers'  # Already known
    
    # Look for API key
    try:
        # Click on API Access if available
        api_buttons = driver.find_elements(By.XPATH, "//*[contains(text(), 'API Access')]")
        if api_buttons:
            api_buttons[0].click()
            time.sleep(2)
        
        # Look for API key in various locations
        api_key_elements = driver.find_elements(By.CSS_SELECTOR, "input[type='text'][value*='-']")
        if api_key_elements:
            for elem in api_key_elements:
                value = elem.get_attribute('value')
                if len(value) > 20:  # API keys are usually long
                    creds['OPENTABLE_API_KEY'] = value
                    break
        
        # Check for API key in page text
        if not creds.get('OPENTABLE_API_KEY'):
            page_text = driver.find_element(By.TAG_NAME, 'body').text
            import re
            key_match = re.search(r'([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})', page_text)
            if key_match:
                creds['OPENTABLE_API_KEY'] = key_match.group(1)
    
    except Exception as e:
        print(f"   Error: {e}")
    
    if creds.get('OPENTABLE_API_KEY'):
        print(f"   ✅ Found OpenTable API key")
    else:
        print("   ⚠️ Could not extract OpenTable API key")
    
    return creds

@safe_extract
def extract_resy():
    """Extract RESY credentials"""
    print("\n📥 Extracting RESY credentials...")
    driver.get("https://resy.com/manager/venues")
    time.sleep(3)
    
    creds = {}
    
    try:
        # Click on 41 Bistro if available
        bistro_links = driver.find_elements(By.XPATH, "//*[contains(text(), '41 Bistro')]")
        if bistro_links:
            bistro_links[0].click()
            time.sleep(2)
            
            # Get venue ID from URL
            current_url = driver.current_url
            import re
            venue_match = re.search(r'/venue/(\d+)', current_url)
            if venue_match:
                creds['RESY_VENUE_ID'] = venue_match.group(1)
        
        # Check page source for venue ID
        if not creds.get('RESY_VENUE_ID'):
            page_source = driver.page_source
            venue_match = re.search(r'"venueId":\s*"?(\d+)"?', page_source)
            if venue_match:
                creds['RESY_VENUE_ID'] = venue_match.group(1)
    
    except Exception as e:
        print(f"   Error: {e}")
    
    if creds:
        print(f"   ✅ Found RESY venue ID")
    else:
        print("   ⚠️ Could not extract RESY credentials")
    
    return creds

# Run extractions
all_extracted = {}

# TOAST
toast_creds = extract_toast()
if toast_creds:
    all_extracted.update(toast_creds)

# Google Business
google_creds = extract_google_business()
if google_creds:
    all_extracted.update(google_creds)

# OpenTable
opentable_creds = extract_opentable()
if opentable_creds:
    all_extracted.update(opentable_creds)

# RESY
resy_creds = extract_resy()
if resy_creds:
    all_extracted.update(resy_creds)

# Close driver
driver.quit()

print("\n" + "="*50)
print("📊 EXTRACTION SUMMARY")
print("="*50)

if all_extracted:
    print(f"\n✅ Successfully extracted {len(all_extracted)} credentials:\n")
    for key, value in all_extracted.items():
        if value and len(str(value)) > 10:
            masked = str(value)[:6] + "..." + str(value)[-4:]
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
    for key, value in all_extracted.items():
        if value and value != 'TO_BE_EXTRACTED':
            existing_env[key] = value
    
    # Write updated .env
    with open('.env', 'w') as f:
        f.write("# 41 BISTRO CREDENTIALS\n")
        f.write(f"# Auto-extracted: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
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
    
    print("✅ .env file updated successfully")
else:
    print("\n⚠️ No credentials were extracted")
    print("Please ensure Chrome is logged into all platforms")

print("\n📝 Next steps:")
print("1. Close Chrome completely")
print("2. Run: python3 chrome_extract.py")
print("3. Or follow manual extraction in GET_CREDENTIALS.md")
print("4. Run: ./quick_test.sh to verify")