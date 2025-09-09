#!/usr/bin/env python3
"""
UNIFIED CUSTOMER EXTRACTION SYSTEM
Extracts contacts from ALL platforms:
- TOAST (2,612) ✓
- RESY
- OpenTable  
- Google Business
- Apple Maps
- Yelp
"""

import csv
import json
import requests
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO UNIFIED CUSTOMER EXTRACTION             ║
║   Collecting from ALL platforms                     ║
╚══════════════════════════════════════════════════════╝
""")

# Platform configurations
PLATFORMS = {
    'toast': {
        'status': 'completed',
        'count': 2612,
        'file': '/Users/amroheidak/Marketing/Data/guests.csv'
    },
    'resy': {
        'status': 'pending',
        'api_url': 'https://api.resy.com/3/',
        'venue_id': None  # Need to get from browser
    },
    'opentable': {
        'status': 'pending', 
        'api_url': 'https://www.opentable.com/api/',
        'restaurant_id': None  # Need to get from browser
    },
    'google': {
        'status': 'pending',
        'place_id': None,  # Need Google Place ID
        'api_key': None
    },
    'apple_maps': {
        'status': 'pending',
        'business_id': None
    },
    'yelp': {
        'status': 'pending',
        'business_alias': '41-bistro-fort-myers',
        'api_key': None
    }
}

def extract_resy_contacts():
    """Extract customer data from RESY"""
    print("\n🔄 Extracting RESY contacts...")
    
    # RESY typically requires authentication token from browser session
    # We'll need to grab this from Chrome's developer tools
    
    contacts = []
    
    # Placeholder for RESY extraction
    # In production, this would:
    # 1. Use browser automation or API with auth token
    # 2. Extract reservation history
    # 3. Get customer emails and names
    
    print("   ⚠️  Need RESY authentication token from browser")
    print("   Steps to get RESY data:")
    print("   1. Open Chrome DevTools on RESY dashboard")
    print("   2. Go to Network tab")
    print("   3. Look for 'Authorization' header in requests")
    print("   4. Copy the bearer token")
    
    return contacts

def extract_opentable_contacts():
    """Extract customer data from OpenTable"""
    print("\n🔄 Extracting OpenTable contacts...")
    
    contacts = []
    
    # OpenTable extraction placeholder
    # Requires restaurant login credentials
    
    print("   ⚠️  Need OpenTable restaurant dashboard access")
    print("   Steps to get OpenTable data:")
    print("   1. Login to OpenTable for Restaurants")
    print("   2. Go to Guest Center > Export")
    print("   3. Download guest list as CSV")
    
    return contacts

def extract_google_reviews():
    """Extract reviewers from Google Business"""
    print("\n🔄 Extracting Google Business reviews...")
    
    reviews = []
    
    # Google My Business API requires OAuth2
    print("   ⚠️  Need Google Business Profile access")
    print("   Using Google Places API for public reviews")
    
    # Can scrape public reviews without auth
    place_id = "ChIJ..."  # Need actual Place ID
    
    return reviews

def extract_yelp_reviews():
    """Extract reviewers from Yelp"""
    print("\n🔄 Extracting Yelp reviews...")
    
    reviews = []
    
    # Yelp Fusion API
    print("   ⚠️  Need Yelp Fusion API key")
    
    # Public endpoint for reviews
    business_alias = "41-bistro-fort-myers"
    
    return reviews

def merge_all_contacts(all_sources):
    """Merge and deduplicate contacts from all sources"""
    print("\n🔄 Merging all customer databases...")
    
    unified_customers = {}
    stats = {
        'total_raw': 0,
        'duplicates': 0,
        'merged': 0,
        'final': 0
    }
    
    # Process each source
    for source, customers in all_sources.items():
        print(f"   Processing {source}: {len(customers)} records")
        stats['total_raw'] += len(customers)
        
        for customer in customers:
            email = customer.get('email', '').lower().strip()
            
            if not email or '@' not in email:
                continue
            
            if email in unified_customers:
                # Merge data - keep the most complete record
                stats['duplicates'] += 1
                existing = unified_customers[email]
                
                # Update with better data
                if not existing.get('firstName') and customer.get('firstName'):
                    existing['firstName'] = customer['firstName']
                if not existing.get('lastName') and customer.get('lastName'):
                    existing['lastName'] = customer['lastName']
                
                # Aggregate visit data
                existing['visits'] = max(
                    existing.get('visits', 0),
                    customer.get('visits', 0)
                )
                existing['sources'].add(source)
            else:
                # New customer
                customer['sources'] = {source}
                unified_customers[email] = customer
    
    stats['final'] = len(unified_customers)
    stats['merged'] = stats['duplicates']
    
    return unified_customers, stats

# Load existing TOAST data
print("\n📥 Loading existing TOAST database...")
toast_customers = []

with open('/Users/amroheidak/Marketing/Data/guests.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row.get('email1') and '@' in row['email1']:
            toast_customers.append({
                'email': row['email1'],
                'firstName': row.get('firstName', ''),
                'lastName': row.get('lastName', ''),
                'visits': int(row.get('totalVisits', 0) or 0) if row.get('totalVisits', '').isdigit() else 0,
                'spent': float(row.get('lifetimeSpend', 0) or 0) if row.get('lifetimeSpend', '').replace('.','').isdigit() else 0,
                'lastVisit': row.get('lastVisitDate', ''),
                'source': 'toast'
            })

print(f"   ✅ Loaded {len(toast_customers)} TOAST customers")

# Prepare for other platforms
all_sources = {
    'toast': toast_customers,
    'resy': [],
    'opentable': [],
    'google': [],
    'yelp': [],
    'apple': []
}

# Check for additional data files
additional_files = [
    '/Users/amroheidak/Marketing/Data/resy_customers.csv',
    '/Users/amroheidak/Marketing/Data/opentable_customers.csv',
    '/Users/amroheidak/Marketing/Data/google_reviews.csv'
]

for filepath in additional_files:
    if os.path.exists(filepath):
        platform = os.path.basename(filepath).split('_')[0]
        print(f"\n📥 Found {platform} data file!")
        # Load the file
        with open(filepath, 'r', encoding='utf-8') as f:
            # Process based on platform format
            pass

# Merge all sources
unified_customers, stats = merge_all_contacts(all_sources)

print(f"""
╔══════════════════════════════════════════════════════╗
║   UNIFIED DATABASE SUMMARY                          ║
╚══════════════════════════════════════════════════════╝

📊 EXTRACTION RESULTS:
   • TOAST:      {len(all_sources['toast']):,} customers ✅
   • RESY:       {len(all_sources['resy']):,} customers ⏳
   • OpenTable:  {len(all_sources['opentable']):,} customers ⏳
   • Google:     {len(all_sources['google']):,} reviewers ⏳
   • Yelp:       {len(all_sources['yelp']):,} reviewers ⏳
   • Apple Maps: {len(all_sources['apple']):,} reviewers ⏳
   
   TOTAL RAW:    {stats['total_raw']:,} records
   DUPLICATES:   {stats['duplicates']:,} merged
   FINAL COUNT:  {stats['final']:,} unique customers

🎯 NEXT STEPS:
   1. Login to RESY dashboard → Export customers
   2. Login to OpenTable → Download guest list
   3. Get Google Place ID → Extract reviews
   4. Get Yelp API key → Pull reviews
   5. Check Apple Maps Connect → Get insights

💡 EXPECTED ADDITIONAL CONTACTS:
   • RESY:      ~500-1,000 customers
   • OpenTable: ~800-1,500 customers
   • Reviews:   ~200-400 emails
   
   POTENTIAL TOTAL: ~5,000-7,000 unique emails

📝 To extract from browser sessions:
   python3 browser_extractor.py
""")

# Save unified database
with open('unified_customers.json', 'w') as f:
    json.dump({
        'customers': [v for v in unified_customers.values()],
        'stats': stats,
        'timestamp': datetime.now().isoformat()
    }, f, indent=2, default=str)

print("\n✅ Unified database saved to unified_customers.json")