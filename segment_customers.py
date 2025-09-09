#!/usr/bin/env python3
"""
Segment 41 Bistro Customers Based on Visit Frequency and Spending
"""

import csv
import json
from datetime import datetime

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO CUSTOMER SEGMENTATION                   ║
╚══════════════════════════════════════════════════════╝
""")

# Read the customer data
customers = []
csv_file = '/Users/amroheidak/Marketing/Data/customers.csv'

print("📥 Loading customer data...")

with open(csv_file, 'r', encoding='latin-1') as f:
    reader = csv.DictReader(f)
    
    for row in reader:
        try:
            visits = int(row.get('# of Visits', 0) or 0)
            spent = float(row.get('Gross Amount', 0) or 0)
            
            # Skip invalid entries
            if visits == 0 and spent == 0:
                continue
                
            customer = {
                'id': row.get('Customer ID', ''),
                'firstName': row.get('First Name', ''),
                'lastName': row.get('Last Name', ''),
                'email': row.get('Email', '').replace('-', ''),
                'phone': row.get('Phone', '').replace('-', '') if row.get('Phone') != '-' else '',
                'visits': visits,
                'totalSpent': spent,
                'avgCheck': spent / visits if visits > 0 else 0
            }
            
            # Clean up email
            if customer['email'] and '@' in customer['email']:
                customers.append(customer)
        except:
            continue

print(f"✅ Loaded {len(customers)} valid customers")

# Calculate percentiles for segmentation
visits_sorted = sorted([c['visits'] for c in customers])
spent_sorted = sorted([c['totalSpent'] for c in customers])

# Define thresholds
visits_75th = visits_sorted[int(len(visits_sorted) * 0.75)]
visits_50th = visits_sorted[int(len(visits_sorted) * 0.50)]
visits_25th = visits_sorted[int(len(visits_sorted) * 0.25)]

spent_75th = spent_sorted[int(len(spent_sorted) * 0.75)]
spent_50th = spent_sorted[int(len(spent_sorted) * 0.50)]

print(f"\n📊 Customer Behavior Patterns:")
print(f"   • Top 25% visit {visits_75th}+ times")
print(f"   • Top 25% spend ${spent_75th:.2f}+")
print(f"   • Median visits: {visits_50th}")
print(f"   • Median spending: ${spent_50th:.2f}")

# Segment customers
vip_customers = []        # High frequency + high value
loyal_regulars = []        # Regular visitors
high_spenders = []         # Low frequency but high value
occasional = []            # Low frequency, moderate spending
dormant = []              # Single visit or very low engagement
new_customers = []         # 1-2 visits (potential to develop)

for customer in customers:
    visits = customer['visits']
    spent = customer['totalSpent']
    avg_check = customer['avgCheck']
    
    # VIP: Top quartile in both visits AND spending
    if visits >= visits_75th and spent >= spent_75th:
        vip_customers.append(customer)
        customer['segment'] = 'VIP'
    
    # High Spenders: High average check but fewer visits (opportunity!)
    elif avg_check > 50 and visits < 10:
        high_spenders.append(customer)
        customer['segment'] = 'High Spender'
    
    # Loyal Regulars: Frequent visitors (10+ visits)
    elif visits >= 10:
        loyal_regulars.append(customer)
        customer['segment'] = 'Loyal Regular'
    
    # New Customers: 1-3 visits (nurture opportunity)
    elif visits <= 3:
        new_customers.append(customer)
        customer['segment'] = 'New Customer'
    
    # Occasional: 4-9 visits
    else:
        occasional.append(customer)
        customer['segment'] = 'Occasional'

# Sort segments by value
vip_customers.sort(key=lambda x: x['totalSpent'], reverse=True)
high_spenders.sort(key=lambda x: x['avgCheck'], reverse=True)
loyal_regulars.sort(key=lambda x: x['visits'], reverse=True)

print("\n🎯 CUSTOMER SEGMENTS:")
print(f"   🌟 VIP Customers: {len(vip_customers)} ({len(vip_customers)*100//len(customers)}%)")
print(f"   💎 High Spenders: {len(high_spenders)} ({len(high_spenders)*100//len(customers)}%)")
print(f"   ✅ Loyal Regulars: {len(loyal_regulars)} ({len(loyal_regulars)*100//len(customers)}%)")
print(f"   🆕 New Customers: {len(new_customers)} ({len(new_customers)*100//len(customers)}%)")
print(f"   📅 Occasional: {len(occasional)} ({len(occasional)*100//len(customers)}%)")

# Display top customers in each segment
print("\n🌟 TOP VIP CUSTOMERS:")
for i, c in enumerate(vip_customers[:10], 1):
    name = f"{c['firstName']} {c['lastName']}".strip() or "Guest"
    print(f"{i:2}. {name:25} ${c['totalSpent']:8.2f} ({c['visits']} visits, ${c['avgCheck']:.2f} avg)")

print("\n💎 TOP HIGH SPENDERS (Opportunity to increase frequency):")
for i, c in enumerate(high_spenders[:10], 1):
    name = f"{c['firstName']} {c['lastName']}".strip() or "Guest"
    print(f"{i:2}. {name:25} ${c['avgCheck']:6.2f} avg ({c['visits']} visits, ${c['totalSpent']:.2f} total)")

print("\n✅ MOST LOYAL REGULARS:")
for i, c in enumerate(loyal_regulars[:10], 1):
    name = f"{c['firstName']} {c['lastName']}".strip() or "Guest"
    print(f"{i:2}. {name:25} {c['visits']:3} visits (${c['totalSpent']:.2f} total)")

# Save segmented email lists
print("\n💾 Saving segmented email lists...")

segments = {
    'vip': vip_customers,
    'high_spenders': high_spenders,
    'loyal_regulars': loyal_regulars,
    'new_customers': new_customers,
    'occasional': occasional
}

for segment_name, segment_list in segments.items():
    emails = [c['email'] for c in segment_list if c['email'] and '@' in c['email']]
    
    if emails:
        filename = f'{segment_name}_emails.txt'
        with open(filename, 'w') as f:
            f.write('\n'.join(emails))
        print(f"   ✅ {filename}: {len(emails)} emails")

# Save master segmented CSV
print("\n📊 Creating master segmented database...")
with open('41bistro_segmented.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['First Name', 'Last Name', 'Email', 'Phone', 'Visits', 'Total Spent', 'Avg Check', 'Segment'])
    
    for customer in customers:
        writer.writerow([
            customer['firstName'],
            customer['lastName'],
            customer['email'],
            customer['phone'],
            customer['visits'],
            f"{customer['totalSpent']:.2f}",
            f"{customer['avgCheck']:.2f}",
            customer.get('segment', 'Unknown')
        ])

print("   ✅ Saved: 41bistro_segmented.csv")

# Marketing recommendations
print("\n" + "="*60)
print("📧 TARGETED MARKETING CAMPAIGNS")
print("="*60)

total_emails = len([c for c in customers if c['email'] and '@' in c['email']])
total_revenue = sum(c['totalSpent'] for c in customers)
avg_customer_value = total_revenue / len(customers)

print(f"""
📊 DATABASE OVERVIEW:
• Total customers: {len(customers)}
• With valid emails: {total_emails} ({total_emails*100//len(customers)}%)
• Total revenue: ${total_revenue:,.2f}
• Average customer value: ${avg_customer_value:.2f}

🎯 CAMPAIGN STRATEGIES:

1. 🌟 VIP APPRECIATION ({len(vip_customers)} customers, ${sum(c['totalSpent'] for c in vip_customers):,.2f} revenue)
   → These customers represent {sum(c['totalSpent'] for c in vip_customers)*100/total_revenue:.1f}% of your revenue!
   • Send: Exclusive invitations, chef's table events
   • Frequency: Weekly personalized emails
   • Goal: Maintain loyalty, increase visit frequency

2. 💎 HIGH SPENDER CULTIVATION ({len(high_spenders)} customers)
   → High check average but low frequency - huge opportunity!
   • Send: Special occasion reminders, wine pairing dinners
   • Frequency: Bi-weekly curated offerings
   • Goal: Increase visit frequency from {sum(c['visits'] for c in high_spenders)/len(high_spenders):.1f} to 10+ visits

3. ✅ LOYAL REGULAR REWARDS ({len(loyal_regulars)} customers)
   → Your bread and butter - keep them happy!
   • Send: Loyalty rewards, birthday specials
   • Frequency: Weekly specials newsletter
   • Goal: Maintain engagement, increase check size

4. 🆕 NEW CUSTOMER NURTURE ({len(new_customers)} customers)
   → Convert first-timers into regulars
   • Send: Welcome series, menu highlights
   • Frequency: 3-email welcome sequence
   • Goal: Get them to visit 5+ times

5. 📅 OCCASIONAL RE-ENGAGEMENT ({len(occasional)} customers)
   → Win back their regular business
   • Send: "We miss you" campaigns, limited-time offers
   • Frequency: Monthly touchpoints
   • Goal: Move to regular category (10+ visits)

💰 REVENUE IMPACT POTENTIAL:
• If 10% of new customers become regulars: +${len(new_customers) * 0.1 * avg_customer_value * 10:.0f}
• If high spenders double frequency: +${sum(c['totalSpent'] for c in high_spenders):,.0f}
• Total potential: +${(len(new_customers) * 0.1 * avg_customer_value * 10) + sum(c['totalSpent'] for c in high_spenders):,.0f} annually
""")

print("\n✅ Segmentation complete! Ready to launch targeted campaigns.")