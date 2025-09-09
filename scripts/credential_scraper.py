#!/usr/bin/env python3
"""
AUTOMATED CREDENTIAL SCRAPER
Extracts API keys from logged-in browser sessions
Works with Chrome where you're already signed in
"""

import os
import json
import sqlite3
import subprocess
from pathlib import Path
import keyring
import browser_cookie3
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class CredentialScraper:
    """Extract credentials from logged-in accounts"""
    
    def __init__(self):
        self.credentials = {}
        self.chrome_profile = self.find_chrome_profile()
        
    def find_chrome_profile(self):
        """Find Chrome profile path"""
        if os.name == 'darwin':  # macOS
            return os.path.expanduser('~/Library/Application Support/Google/Chrome/Default')
        elif os.name == 'posix':  # Linux
            return os.path.expanduser('~/.config/google-chrome/Default')
        else:  # Windows
            return os.path.expanduser(r'%LOCALAPPDATA%\Google\Chrome\User Data\Default')
    
    def setup_chrome_driver(self):
        """Setup Chrome with existing profile"""
        options = Options()
        options.add_argument(f'--user-data-dir={os.path.dirname(self.chrome_profile)}')
        options.add_argument('--profile-directory=Default')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # Use existing Chrome session
        driver = webdriver.Chrome(options=options)
        return driver
    
    def scrape_toast(self):
        """Extract TOAST credentials from logged-in session"""
        print("🍞 Extracting TOAST credentials...")
        
        driver = self.setup_chrome_driver()
        try:
            # Navigate to TOAST API settings
            driver.get('https://www.toasttab.com/login')
            time.sleep(2)
            
            # Check if already logged in
            if 'dashboard' in driver.current_url:
                print("✅ Already logged into TOAST")
                
                # Navigate to API settings
                driver.get('https://www.toasttab.com/settings/api')
                time.sleep(3)
                
                # Find API token element
                try:
                    token_element = driver.find_element(By.CSS_SELECTOR, '[data-testid="api-token"]')
                    self.credentials['TOAST_API_TOKEN'] = token_element.text
                    
                    # Get Restaurant GUID
                    guid_element = driver.find_element(By.CSS_SELECTOR, '[data-testid="restaurant-guid"]')
                    self.credentials['TOAST_RESTAURANT_GUID'] = guid_element.text
                    
                    print("✅ TOAST credentials extracted")
                except:
                    # Try alternative method
                    # Look in localStorage
                    token = driver.execute_script("return localStorage.getItem('toast_api_token');")
                    if token:
                        self.credentials['TOAST_API_TOKEN'] = token
                        print("✅ TOAST token found in localStorage")
            else:
                print("⚠️ Not logged into TOAST - please login first")
                
        except Exception as e:
            print(f"❌ TOAST scraping failed: {e}")
        finally:
            driver.quit()
    
    def scrape_opentable(self):
        """Extract OpenTable credentials"""
        print("🍽️ Extracting OpenTable credentials...")
        
        driver = self.setup_chrome_driver()
        try:
            driver.get('https://restaurant.opentable.com/')
            time.sleep(2)
            
            if 'login' not in driver.current_url:
                print("✅ Already logged into OpenTable")
                
                # Navigate to marketing/API section
                driver.get('https://restaurant.opentable.com/marketing/api')
                time.sleep(3)
                
                # Extract API key
                try:
                    api_key = driver.find_element(By.CLASS_NAME, 'api-key-display').text
                    self.credentials['OPENTABLE_API_KEY'] = api_key
                    
                    # Get restaurant ID from URL or page
                    restaurant_id = driver.execute_script(
                        "return document.querySelector('[data-restaurant-id]').getAttribute('data-restaurant-id');"
                    )
                    if not restaurant_id:
                        # Try extracting from URL
                        current_url = driver.current_url
                        if '/restaurant/' in current_url:
                            restaurant_id = current_url.split('/restaurant/')[1].split('/')[0]
                    
                    self.credentials['OPENTABLE_RESTAURANT_ID'] = restaurant_id or '41-bistro-fort-myers'
                    print("✅ OpenTable credentials extracted")
                except:
                    print("⚠️ Could not find API key - may need to request it")
                    
        except Exception as e:
            print(f"❌ OpenTable scraping failed: {e}")
        finally:
            driver.quit()
    
    def scrape_google_business(self):
        """Extract Google Business Profile info"""
        print("🗺️ Extracting Google Business credentials...")
        
        driver = self.setup_chrome_driver()
        try:
            driver.get('https://business.google.com/')
            time.sleep(3)
            
            if 'accounts.google.com' not in driver.current_url:
                print("✅ Already logged into Google Business")
                
                # Get account ID from page
                account_id = driver.execute_script(
                    "return window.location.href.match(/accounts\\/([0-9]+)/)?.[1];"
                )
                if account_id:
                    self.credentials['GOOGLE_BUSINESS_ACCOUNT_ID'] = account_id
                
                # Navigate to specific location
                driver.get('https://business.google.com/locations')
                time.sleep(3)
                
                # Find 41 Bistro location
                locations = driver.find_elements(By.CLASS_NAME, 'location-name')
                for loc in locations:
                    if '41 Bistro' in loc.text or 'Bistro 41' in loc.text:
                        loc.click()
                        time.sleep(2)
                        
                        # Extract location ID from URL
                        location_id = driver.execute_script(
                            "return window.location.href.match(/locations\\/([0-9]+)/)?.[1];"
                        )
                        if location_id:
                            self.credentials['GOOGLE_BUSINESS_LOCATION_ID'] = location_id
                        break
                
                print("✅ Google Business credentials extracted")
                
        except Exception as e:
            print(f"❌ Google Business scraping failed: {e}")
        finally:
            driver.quit()
    
    def scrape_resy(self):
        """Extract RESY venue ID"""
        print("🍷 Extracting RESY credentials...")
        
        driver = self.setup_chrome_driver()
        try:
            driver.get('https://resy.com/manager')
            time.sleep(2)
            
            if 'login' not in driver.current_url:
                print("✅ Already logged into RESY")
                
                # Get venue ID from dashboard
                venue_id = driver.execute_script(
                    "return window.__PRELOADED_STATE__?.venue?.id || document.querySelector('[data-venue-id]')?.getAttribute('data-venue-id');"
                )
                
                if venue_id:
                    self.credentials['RESY_VENUE_ID'] = venue_id
                    print("✅ RESY venue ID extracted")
                else:
                    # Try alternative: look in network requests
                    venue_id = driver.execute_script("""
                        const entries = performance.getEntriesByType('resource');
                        for(let entry of entries) {
                            if(entry.name.includes('venue_id=')) {
                                return entry.name.match(/venue_id=([0-9]+)/)?.[1];
                            }
                        }
                    """)
                    if venue_id:
                        self.credentials['RESY_VENUE_ID'] = venue_id
                        
        except Exception as e:
            print(f"❌ RESY scraping failed: {e}")
        finally:
            driver.quit()
    
    def scrape_yelp(self):
        """Extract Yelp business ID"""
        print("⭐ Extracting Yelp credentials...")
        
        driver = self.setup_chrome_driver()
        try:
            driver.get('https://biz.yelp.com/')
            time.sleep(2)
            
            if 'login' not in driver.current_url:
                print("✅ Already logged into Yelp")
                
                # Get business ID
                biz_id = driver.execute_script(
                    "return window.location.href.match(/biz_id=([^&]+)/)?.[1] || document.querySelector('[data-biz-id]')?.getAttribute('data-biz-id');"
                )
                
                if not biz_id:
                    # Try from dashboard URL
                    driver.get('https://biz.yelp.com/home')
                    time.sleep(2)
                    biz_id = driver.execute_script(
                        "return document.querySelector('.biz-name')?.getAttribute('href')?.match(/biz\\/([^?]+)/)?.[1];"
                    )
                
                if biz_id:
                    self.credentials['YELP_BUSINESS_ID'] = biz_id
                    print("✅ Yelp business ID extracted")
                    
        except Exception as e:
            print(f"❌ Yelp scraping failed: {e}")
        finally:
            driver.quit()
    
    def save_credentials(self):
        """Save extracted credentials to .env file"""
        print("\n📝 Saving credentials to .env file...")
        
        # Read existing .env if it exists
        existing = {}
        if os.path.exists('.env'):
            with open('.env', 'r') as f:
                for line in f:
                    if '=' in line and not line.startswith('#'):
                        key, value = line.strip().split('=', 1)
                        existing[key] = value
        
        # Merge with new credentials
        existing.update(self.credentials)
        
        # Write back to .env
        with open('.env', 'w') as f:
            f.write("# 41 BISTRO CREDENTIALS - Auto-extracted\n")
            f.write(f"# Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Required credentials
            f.write("# REQUIRED - Core Systems\n")
            for key in ['TOAST_API_TOKEN', 'TOAST_RESTAURANT_GUID', 'ANTHROPIC_API_KEY', 'BREVO_API_KEY']:
                value = existing.get(key, 'MISSING_PLEASE_ADD')
                f.write(f"{key}={value}\n")
            
            f.write("\n# EXTRACTED - From Browser\n")
            for key, value in self.credentials.items():
                if key not in ['TOAST_API_TOKEN', 'TOAST_RESTAURANT_GUID']:
                    f.write(f"{key}={value}\n")
            
            f.write("\n# BUSINESS INFO\n")
            f.write("BUSINESS_EMAIL=chef@41bistro.com\n")
            f.write("BUSINESS_HOURS=11:00 AM - 10:00 PM\n")
            
            f.write("\n# LOCAL SETUP\n")
            f.write("DATABASE_HOST=localhost\n")
            f.write("DATABASE_NAME=bistro_marketing\n")
            f.write("OLLAMA_HOST=localhost:11434\n")
        
        print(f"✅ Saved {len(self.credentials)} credentials to .env")
        
        # Display what we found
        print("\n📊 Extraction Summary:")
        print("=" * 40)
        for key, value in self.credentials.items():
            masked_value = value[:4] + "***" if len(value) > 4 else "***"
            print(f"✅ {key}: {masked_value}")
        
        missing = []
        for required in ['TOAST_API_TOKEN', 'ANTHROPIC_API_KEY', 'BREVO_API_KEY']:
            if required not in self.credentials:
                missing.append(required)
        
        if missing:
            print("\n⚠️ Still need to add manually:")
            for m in missing:
                print(f"  - {m}")

# Main execution
if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════╗
    ║   41 BISTRO CREDENTIAL EXTRACTOR                    ║
    ║   Extracting from logged-in Chrome sessions         ║
    ╚══════════════════════════════════════════════════════╝
    """)
    
    print("\n⚠️ Make sure you're logged into these services in Chrome:")
    print("  • TOAST (toasttab.com)")
    print("  • OpenTable (restaurant.opentable.com)")
    print("  • Google Business (business.google.com)")
    print("  • RESY Manager (resy.com/manager)")
    print("  • Yelp for Business (biz.yelp.com)")
    print("\nPress Enter to continue...")
    input()
    
    scraper = CredentialScraper()
    
    # Run extractions
    scraper.scrape_toast()
    scraper.scrape_opentable()
    scraper.scrape_google_business()
    scraper.scrape_resy()
    scraper.scrape_yelp()
    
    # Save results
    scraper.save_credentials()
    
    print("\n✅ Extraction complete! Check your .env file")
    print("📌 Remember to add ANTHROPIC_API_KEY and BREVO_API_KEY manually")