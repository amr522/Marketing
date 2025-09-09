#!/usr/bin/env python3
"""
Import and Process TOAST Customer Export
Segments customers and prepares for marketing automation
"""

import csv
import json
import os
from datetime import datetime, timedelta
import re

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO CUSTOMER IMPORT & SEGMENTATION          ║
╚══════════════════════════════════════════════════════╝
""")

# Check for customer export file
csv_file = '/Users/amroheidak/Marketing/Data/customers.csv'

# Check if file exists
if not os.path.exists(csv_file):
    possible_files = ['customers.csv', 'guest_database.csv', 'customer_export.csv', 'Guest Database.csv']
    csv_file = None
    
    for filename in possible_files:
        if os.path.exists(filename):
            csv_file = filename
            break

if not csv_file:
    print("""
⚠️ No customer export file found!

Please:
1. Login to TOAST: https://www.toasttab.com/login
2. Go to: Reports → Guest Database
3. Set date range: October 2021 - Today  
4. Export as CSV
5. Save the file as 'customers.csv' in this folder

Then run this script again.
""")
    exit(1)

print(f"✅ Found customer file: {csv_file}")

# Read CSV file
customers = []
total_revenue = 0
emails_found = 0
phones_found = 0

print(f"\n📥 Reading customer data...")

with open(csv_file, 'r', encoding='latin-1') as f:
    # Try to detect delimiter
    first_line = f.readline()
    f.seek(0)
    
    delimiter = ',' if ',' in first_line else '\t'
    reader = csv.DictReader(f, delimiter=delimiter)
    
    # Print headers to understand structure
    print(f"   Columns found: {', '.join(reader.fieldnames[:5])}...")
    
    for row in reader:
        # Try various column name possibilities
        customer = {
            'firstName': row.get('First Name') or row.get('first_name') or row.get('FirstName') or row.get('Guest First Name') or '',
            'lastName': row.get('Last Name') or row.get('last_name') or row.get('LastName') or row.get('Guest Last Name') or '',
            'email': row.get('Email') or row.get('email') or row.get('Email Address') or row.get('Guest Email') or '',
            'phone': row.get('Phone') or row.get('phone') or row.get('Phone Number') or row.get('Guest Phone') or '',
            'visits': int(row.get('# of Visits', 0) or row.get('Visit Count', 0) or row.get('Visits', 0) or 1),
            'totalSpent': float(row.get('Gross Amount', 0) or row.get('Total Spent', 0) or row.get('Revenue', 0) or 0),
            'lastVisit': row.get('Last Visit') or row.get('Last Order Date') or row.get('Most Recent Visit') or '',
            'firstVisit': row.get('First Visit') or row.get('First Order Date') or row.get('Customer Since') or '',
            'avgCheckSize': float(row.get('Average Check', 0) or row.get('Avg Check', 0) or row.get('Average Spend', 0) or 0),
            'favoriteItems': row.get('Favorite Items') or row.get('Top Items') or '',
            'source': row.get('Source') or row.get('Channel') or 'POS'
        }
        
        # Clean phone number
        if customer['phone']:
            # Remove non-numeric characters
            phone_clean = re.sub(r'[^\d]', '', customer['phone'])
            if len(phone_clean) == 10:
                customer['phone'] = f"({phone_clean[:3]}) {phone_clean[3:6]}-{phone_clean[6:]}"
            elif len(phone_clean) == 11 and phone_clean[0] == '1':
                customer['phone'] = f"({phone_clean[1:4]}) {phone_clean[4:7]}-{phone_clean[7:]}"
        
        # Clean email
        if customer['email']:
            customer['email'] = customer['email'].lower().strip()
            emails_found += 1
        
        if customer['phone']:
            phones_found += 1
        
        total_revenue += customer['totalSpent']
        
        # Calculate average if not provided
        if customer['avgCheckSize'] == 0 and customer['visits'] > 0:
            customer['avgCheckSize'] = customer['totalSpent'] / customer['visits']
        
        customers.append(customer)

print(f"✅ Imported {len(customers)} customers")
print(f"   • With email: {emails_found} ({emails_found*100//len(customers)}%)")
print(f"   • With phone: {phones_found} ({phones_found*100//len(customers)}%)")
print(f"   • Total revenue: ${total_revenue:,.2f}")

# Segment customers
print("\n🎯 Segmenting customers...")

vip_customers = []        # High value, frequent visitors
regulars = []             # Visit weekly/monthly
occasional = []           # Visit quarterly
dormant = []             # Haven't visited in 90+ days
lunch_segment = []        # Primarily lunch visitors
dinner_segment = []       # Primarily dinner visitors
new_customers = []        # First visited in last 30 days

today = datetime.now()

for customer in customers:
    # Determine recency
    try:
        if customer['lastVisit']:
            # Parse various date formats
            last_visit = None
            for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S', '%m/%d/%y']:
                try:
                    last_visit = datetime.strptime(customer['lastVisit'].split('T')[0], fmt)
                    break
                except:
                    continue
            
            if last_visit:
                days_since = (today - last_visit).days
                
                # Check if new customer
                if customer['firstVisit']:
                    try:
                        first_visit = datetime.strptime(customer['firstVisit'].split('T')[0], '%Y-%m-%d')
                        if (today - first_visit).days <= 30:
                            new_customers.append(customer)
                    except:
                        pass
                
                # Segment by recency and frequency
                if days_since > 90:
                    dormant.append(customer)
                elif customer['visits'] >= 12 and customer['totalSpent'] >= 500:
                    vip_customers.append(customer)
                elif customer['visits'] >= 4:
                    regulars.append(customer)
                else:
                    occasional.append(customer)
    except:
        occasional.append(customer)
    
    # Try to determine meal preference from notes or time
    if 'lunch' in str(customer.get('favoriteItems', '')).lower():
        lunch_segment.append(customer)
    elif 'dinner' in str(customer.get('favoriteItems', '')).lower():
        dinner_segment.append(customer)

# Display segments
print("\n📊 CUSTOMER SEGMENTS:")
print(f"   🌟 VIP Customers: {len(vip_customers)} (visit monthly+, high value)")
print(f"   ✅ Regulars: {len(regulars)} (visit quarterly)")
print(f"   📅 Occasional: {len(occasional)} (visit occasionally)")
print(f"   😴 Dormant: {len(dormant)} (haven't visited in 90+ days)")
print(f"   🆕 New Customers: {len(new_customers)} (joined last 30 days)")

# Top customers
print("\n🏆 TOP 10 VIP CUSTOMERS:")
top_customers = sorted(customers, key=lambda x: x['totalSpent'], reverse=True)[:10]

for i, customer in enumerate(top_customers, 1):
    name = f"{customer['firstName']} {customer['lastName']}".strip() or "Guest"
    print(f"{i:2}. {name:20} ${customer['totalSpent']:8.2f} ({customer['visits']} visits)")

# Save segmented lists
print("\n💾 Saving customer segments...")

# Save master list
with open('41bistro_customers_master.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['First Name', 'Last Name', 'Email', 'Phone', 'Visits', 'Total Spent', 'Avg Check', 'Last Visit', 'Segment'])
    
    for customer in customers:
        segment = 'Unknown'
        if customer in vip_customers:
            segment = 'VIP'
        elif customer in regulars:
            segment = 'Regular'
        elif customer in dormant:
            segment = 'Dormant'
        elif customer in new_customers:
            segment = 'New'
        else:
            segment = 'Occasional'
        
        writer.writerow([
            customer['firstName'],
            customer['lastName'],
            customer['email'],
            customer['phone'],
            customer['visits'],
            f"{customer['totalSpent']:.2f}",
            f"{customer['avgCheckSize']:.2f}",
            customer['lastVisit'],
            segment
        ])

print("   ✅ Saved: 41bistro_customers_master.csv")

# Save email lists for each segment
segments_to_save = [
    ('vip_emails.txt', vip_customers, 'VIP'),
    ('regular_emails.txt', regulars, 'Regular'),
    ('dormant_emails.txt', dormant, 'Dormant'),
    ('new_customer_emails.txt', new_customers, 'New')
]

for filename, segment_list, segment_name in segments_to_save:
    emails = [c['email'] for c in segment_list if c['email']]
    if emails:
        with open(filename, 'w') as f:
            f.write('\n'.join(emails))
        print(f"   ✅ Saved: {filename} ({len(emails)} emails)")

# Create marketing summary
print("\n" + "="*60)
print("📧 MARKETING CAMPAIGN RECOMMENDATIONS")
print("="*60)

print(f"""
1. 🌟 VIP RE-ENGAGEMENT ({len(vip_customers)} customers)
   • Send: Weekly specials, exclusive events
   • Tone: Personalized, appreciative
   • Offer: VIP-only wine dinners, chef's table

2. ✅ REGULAR RETENTION ({len(regulars)} customers)
   • Send: Bi-weekly updates
   • Tone: Friendly, informative
   • Offer: Loyalty rewards, birthday specials

3. 😴 WIN-BACK CAMPAIGN ({len(dormant)} customers)
   • Send: "We miss you" with special offer
   • Tone: Warm, inviting
   • Offer: 20% off return visit

4. 🆕 NEW CUSTOMER NURTURE ({len(new_customers)} customers)
   • Send: Welcome series (3 emails)
   • Tone: Educational, welcoming
   • Offer: Second visit discount

TOTAL MARKETING REACH:
• Email contacts: {emails_found}
• Phone contacts: {phones_found}
• Total database: {len(customers)} customers
• Total revenue tracked: ${total_revenue:,.2f}
""")

# Save summary
with open('import_summary.json', 'w') as f:
    json.dump({
        'import_date': datetime.now().isoformat(),
        'total_customers': len(customers),
        'emails_found': emails_found,
        'phones_found': phones_found,
        'total_revenue': total_revenue,
        'segments': {
            'vip': len(vip_customers),
            'regular': len(regulars),
            'occasional': len(occasional),
            'dormant': len(dormant),
            'new': len(new_customers)
        },
        'source_file': csv_file
    }, f, indent=2)

print("\n✅ Import complete! Ready to start marketing automation.")
print("\n📝 Next step: Add your Anthropic API key to .env file")