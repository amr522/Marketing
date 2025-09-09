#!/usr/bin/env python3
"""
TOAST Direct Login and Credential Extractor
Uses Selenium to login and extract API credentials
"""

import time
import json
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException

print("""
╔══════════════════════════════════════════════════════╗
║   TOAST API CREDENTIAL EXTRACTOR                    ║
║   Logging in to extract credentials...              ║
╚══════════════════════════════════════════════════════╝
""")

# Configure Chrome
chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

# Add user agent to appear more human
chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

try:
    print("🌐 Opening Chrome...")
    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    # Go to TOAST login page
    print("📍 Navigating to TOAST login...")
    driver.get("https://www.toasttab.com/login")
    time.sleep(3)
    
    # Login
    print("🔐 Logging in with provided credentials...")
    try:
        # Find and fill email field
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "email"))
        )
        email_field.send_keys("amr522@gmail.com")
        
        # Find and fill password field
        password_field = driver.find_element(By.NAME, "password")
        password_field.send_keys("19050Fort$$")
        
        # Click login button
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()
        
        print("⏳ Waiting for login to complete...")
        time.sleep(5)
        
    except Exception as e:
        print(f"❌ Login failed: {e}")
        driver.quit()
        exit(1)
    
    # Navigate to API settings page
    print("📊 Navigating to API settings...")
    driver.get("https://www.toasttab.com/restaurants/admin/integrations/api-settings")
    time.sleep(5)
    
    # Extract credentials
    print("🔍 Extracting API credentials...")
    credentials = {}
    
    try:
        # Get page source to search for credentials
        page_source = driver.page_source
        
        # Look for API token (usually starts with eyJ)
        token_match = re.search(r'(eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+)', page_source)
        if token_match:
            credentials['TOAST_API_TOKEN'] = token_match.group(1)
            print("   ✅ Found API Token")
        
        # Look for GUIDs (format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
        guid_pattern = r'([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})'
        guids = re.findall(guid_pattern, page_source, re.IGNORECASE)
        
        if guids:
            # First GUID is usually the restaurant GUID
            credentials['TOAST_RESTAURANT_GUID'] = guids[0]
            print("   ✅ Found Restaurant GUID")
            
            # Second GUID might be location ID
            if len(guids) > 1:
                credentials['TOAST_LOCATION_ID'] = guids[1]
                print("   ✅ Found Location ID")
        
        # Try to find in visible text elements
        if not credentials.get('TOAST_API_TOKEN'):
            elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'eyJ')]")
            if elements:
                for elem in elements:
                    text = elem.text
                    token_match = re.search(r'(eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+)', text)
                    if token_match:
                        credentials['TOAST_API_TOKEN'] = token_match.group(1)
                        print("   ✅ Found API Token in page text")
                        break
        
        # Look for input fields that might contain the values
        if not credentials.get('TOAST_API_TOKEN'):
            inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='password']")
            for inp in inputs:
                value = inp.get_attribute('value')
                if value and value.startswith('eyJ'):
                    credentials['TOAST_API_TOKEN'] = value
                    print("   ✅ Found API Token in input field")
                    break
        
    except Exception as e:
        print(f"⚠️ Error extracting credentials: {e}")
    
    # Close driver
    driver.quit()
    
    # Update .env file if we found credentials
    if credentials:
        print(f"\n✅ Successfully extracted {len(credentials)} credentials:")
        for key, value in credentials.items():
            masked = value[:10] + "..." + value[-6:] if len(value) > 20 else value
            print(f"   • {key}: {masked}")
        
        print("\n📝 Updating .env file...")
        
        # Read existing .env
        import os
        existing_env = {}
        if os.path.exists('.env'):
            with open('.env', 'r') as f:
                for line in f:
                    if '=' in line and not line.startswith('#'):
                        key, value = line.strip().split('=', 1)
                        existing_env[key] = value
        
        # Update with new TOAST credentials
        existing_env.update(credentials)
        
        # Write back to .env
        with open('.env', 'w') as f:
            f.write("# 41 BISTRO CREDENTIALS\n")
            f.write(f"# TOAST extracted: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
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
        
        print("✅ .env file updated with TOAST credentials!")
        print("\n📊 Next steps:")
        print("1. Add your Anthropic API key to .env")
        print("2. Run: ./quick_test.sh to verify")
        print("3. Start system: ./claude_session.sh")
    else:
        print("\n⚠️ Could not extract credentials automatically")
        print("Please follow the manual instructions in GET_CREDENTIALS.md")
    
except Exception as e:
    print(f"❌ Failed to initialize Chrome: {e}")
    print("\nMake sure Chrome and chromedriver are installed:")
    print("brew install --cask chromedriver")
    exit(1)