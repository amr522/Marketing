#!/usr/bin/env python3
"""
Analyze 41 Bistro Guest Data from TOAST
Complete customer segmentation and marketing analysis
"""

import csv
import json
from datetime import datetime, timedelta
from collections import defaultdict

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO GUEST ANALYSIS & SEGMENTATION           ║
╚══════════════════════════════════════════════════════╝
""")

# Read guest data
guests = []
csv_file = '/Users/amroheidak/Marketing/Data/guests.csv'

print("📥 Loading guest data from TOAST...")

with open(csv_file, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    
    for row in reader:
        try:
            # Parse guest data
            guest = {
                'email': row.get('email1', ''),
                'emailPreference': row.get('email1MarketingPreference', ''),
                'phone': row.get('phone1', ''),
                'firstName': row.get('firstName', ''),
                'lastName': row.get('lastName', ''),
                'firstVisit': row.get('firstVisitDate', ''),
                'lastVisit': row.get('lastVisitDate', ''),
                'diningBehavior': row.get('lastDiningBehavior', ''),
                'totalVisits': int(row.get('totalVisits', 0) or 0),
                'averageSpend': float(row.get('averageSpend', 0) or 0),
                'averageTip': float(row.get('averageTip', 0) or 0),
                'averageTipPercent': float(row.get('averageTipPercentage', 0) or 0),
                'lifetimeSpend': float(row.get('lifetimeSpend', 0) or 0),
                'guestGuid': row.get('guestGuid', '')
            }
            
            # Clean email
            if guest['email'] and '@' in guest['email']:
                guests.append(guest)
            elif guest['phone']:  # Include guests with phone but no email
                guests.append(guest)
                
        except Exception as e:
            continue

print(f"✅ Loaded {len(guests)} guest records")

# Calculate statistics
total_revenue = sum(g['lifetimeSpend'] for g in guests)
subscribed = [g for g in guests if g['emailPreference'] == 'SUBSCRIBED']
unsubscribed = [g for g in guests if g['emailPreference'] == 'UNSUBSCRIBED']
with_email = [g for g in guests if g['email'] and '@' in g['email']]
with_phone = [g for g in guests if g['phone']]

print(f"\n📊 DATABASE OVERVIEW:")
print(f"   • Total guests: {len(guests)}")
print(f"   • With email: {len(with_email)} ({len(with_email)*100//len(guests)}%)")
print(f"   • Email subscribed: {len(subscribed)} ({len(subscribed)*100//max(len(with_email), 1)}% of emails)")
print(f"   • With phone: {len(with_phone)} ({len(with_phone)*100//len(guests)}%)")
print(f"   • Total lifetime revenue: ${total_revenue:,.2f}")

# Analyze visit recency
today = datetime.now()
active_30 = []
active_90 = []
inactive_180 = []
dormant = []

for guest in guests:
    if guest['lastVisit']:
        try:
            # Parse date
            last_visit = datetime.fromisoformat(guest['lastVisit'].split('T')[0])
            days_since = (today - last_visit).days
            
            if days_since <= 30:
                active_30.append(guest)
            elif days_since <= 90:
                active_90.append(guest)
            elif days_since <= 180:
                inactive_180.append(guest)
            else:
                dormant.append(guest)
                
            guest['daysSinceVisit'] = days_since
        except:
            guest['daysSinceVisit'] = 999

print(f"\n📅 VISIT RECENCY:")
print(f"   • Active (last 30 days): {len(active_30)} guests")
print(f"   • Regular (last 90 days): {len(active_90)} guests")
print(f"   • Inactive (91-180 days): {len(inactive_180)} guests")
print(f"   • Dormant (180+ days): {len(dormant)} guests")

# Segment by behavior
vip_customers = []
high_frequency = []
high_value = []
regulars = []
occasional = []
new_customers = []
at_risk = []

for guest in guests:
    visits = guest['totalVisits']
    lifetime = guest['lifetimeSpend']
    avg_spend = guest['averageSpend']
    days_since = guest.get('daysSinceVisit', 999)
    
    # VIP: High frequency + high lifetime value
    if visits >= 20 and lifetime >= 1000:
        vip_customers.append(guest)
        guest['segment'] = 'VIP'
    
    # High frequency: Visit often but lower spend
    elif visits >= 20:
        high_frequency.append(guest)
        guest['segment'] = 'High Frequency'
    
    # High value: High average spend but fewer visits
    elif avg_spend >= 75:
        high_value.append(guest)
        guest['segment'] = 'High Value'
    
    # At risk: Used to be regular but haven't visited recently
    elif visits >= 10 and days_since > 90:
        at_risk.append(guest)
        guest['segment'] = 'At Risk'
    
    # Regular: 5-19 visits
    elif visits >= 5:
        regulars.append(guest)
        guest['segment'] = 'Regular'
    
    # New: 1-2 visits
    elif visits <= 2:
        new_customers.append(guest)
        guest['segment'] = 'New'
    
    # Occasional: 3-4 visits
    else:
        occasional.append(guest)
        guest['segment'] = 'Occasional'

print(f"\n🎯 CUSTOMER SEGMENTS:")
print(f"   🌟 VIP (20+ visits, $1000+ spent): {len(vip_customers)} guests")
print(f"   🔄 High Frequency (20+ visits): {len(high_frequency)} guests")
print(f"   💎 High Value ($75+ avg check): {len(high_value)} guests")
print(f"   ⚠️ At Risk (10+ visits but 90+ days ago): {len(at_risk)} guests")
print(f"   ✅ Regular (5-19 visits): {len(regulars)} guests")
print(f"   🆕 New (1-2 visits): {len(new_customers)} guests")
print(f"   📅 Occasional (3-4 visits): {len(occasional)} guests")

# Analyze dining behavior
dine_in = [g for g in guests if 'DINE_IN' in g.get('diningBehavior', '')]
take_out = [g for g in guests if 'TAKE_OUT' in g.get('diningBehavior', '')]
delivery = [g for g in guests if 'DELIVERY' in g.get('diningBehavior', '')]

print(f"\n🍽️ DINING PREFERENCES:")
print(f"   • Dine In: {len(dine_in)} ({len(dine_in)*100//len(guests)}%)")
print(f"   • Take Out: {len(take_out)} ({len(take_out)*100//len(guests)}%)")
print(f"   • Delivery: {len(delivery)} ({len(delivery)*100//len(guests)}%)")

# Top customers
print(f"\n🏆 TOP 10 VIP CUSTOMERS:")
top_vips = sorted(vip_customers, key=lambda x: x['lifetimeSpend'], reverse=True)[:10]
for i, g in enumerate(top_vips, 1):
    name = f"{g['firstName']} {g['lastName']}".strip() or "Guest"
    print(f"{i:2}. {name:25} ${g['lifetimeSpend']:8.2f} ({g['totalVisits']} visits, ${g['averageSpend']:.2f} avg)")

print(f"\n💎 TOP HIGH-VALUE GUESTS (Opportunity):")
top_value = sorted(high_value, key=lambda x: x['averageSpend'], reverse=True)[:10]
for i, g in enumerate(top_value, 1):
    name = f"{g['firstName']} {g['lastName']}".strip() or "Guest"
    print(f"{i:2}. {name:25} ${g['averageSpend']:6.2f} avg ({g['totalVisits']} visits)")

# Save segmented email lists
print(f"\n💾 Saving segmented email lists...")

segments_to_save = {
    'vip': (vip_customers, 'VIP customers - your best guests'),
    'high_frequency': (high_frequency, 'Frequent visitors'),
    'high_value': (high_value, 'High spenders per visit'),
    'at_risk': (at_risk, 'At risk of churning'),
    'regular': (regulars, 'Regular customers'),
    'new': (new_customers, 'New customers to nurture'),
    'active_30': (active_30, 'Visited in last 30 days'),
    'dormant': (dormant, 'Haven\'t visited in 180+ days')
}

for segment_name, (segment_list, description) in segments_to_save.items():
    # Only save subscribed emails
    emails = [g['email'] for g in segment_list 
              if g['email'] and '@' in g['email'] 
              and g['emailPreference'] != 'UNSUBSCRIBED']
    
    if emails:
        filename = f'segment_{segment_name}.txt'
        with open(filename, 'w') as f:
            f.write('\n'.join(emails))
        print(f"   ✅ {filename}: {len(emails)} subscribed emails ({description})")

# Save master CSV with all data
print(f"\n📊 Creating master database...")
with open('41bistro_guests_master.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['First Name', 'Last Name', 'Email', 'Phone', 'Email Status', 
                     'Total Visits', 'Lifetime Spend', 'Avg Spend', 'Avg Tip %',
                     'Last Visit', 'Days Since Visit', 'Segment', 'Dining Preference'])
    
    for guest in guests:
        writer.writerow([
            guest['firstName'],
            guest['lastName'],
            guest['email'],
            guest['phone'],
            guest['emailPreference'],
            guest['totalVisits'],
            f"{guest['lifetimeSpend']:.2f}",
            f"{guest['averageSpend']:.2f}",
            f"{guest['averageTipPercent']*100:.1f}%",
            guest['lastVisit'][:10] if guest['lastVisit'] else '',
            guest.get('daysSinceVisit', ''),
            guest.get('segment', 'Unknown'),
            guest.get('diningBehavior', '')
        ])

print("   ✅ Saved: 41bistro_guests_master.csv")

# Marketing recommendations
print(f"\n" + "="*60)
print("📧 MARKETING CAMPAIGN RECOMMENDATIONS")
print("="*60)

vip_revenue = sum(g['lifetimeSpend'] for g in vip_customers)
at_risk_revenue = sum(g['lifetimeSpend'] for g in at_risk)

print(f"""
💰 REVENUE ANALYSIS:
• VIP customers ({len(vip_customers)}): ${vip_revenue:,.2f} ({vip_revenue*100/total_revenue:.1f}% of revenue)
• At-risk customers ({len(at_risk)}): ${at_risk_revenue:,.2f} potential loss
• Average customer value: ${total_revenue/len(guests):.2f}
• Average visit frequency: {sum(g['totalVisits'] for g in guests)/len(guests):.1f} visits

🎯 IMMEDIATE ACTIONS:

1. 🚨 WIN-BACK AT-RISK VIPs ({len([g for g in at_risk if g['lifetimeSpend'] > 500])} customers)
   → These customers spent ${sum(g['lifetimeSpend'] for g in at_risk if g['lifetimeSpend'] > 500):,.2f}
   • Campaign: "We Miss You" with personal note from chef
   • Offer: 20% off next visit or complimentary appetizer
   • Send: IMMEDIATELY

2. 🌟 VIP APPRECIATION ({len(vip_customers)} customers)
   → Generate {vip_revenue*100/total_revenue:.1f}% of your revenue!
   • Campaign: Exclusive wine dinner invitations
   • Offer: VIP-only events, birthday rewards
   • Frequency: Monthly touchpoint

3. 💎 CONVERT HIGH-VALUE TO REGULARS ({len(high_value)} customers)
   → Average ${sum(g['averageSpend'] for g in high_value)/len(high_value):.2f} per visit!
   • Campaign: Encourage more frequent visits
   • Offer: Loyalty program, 4th visit free appetizer
   • Goal: Increase from {sum(g['totalVisits'] for g in high_value)/len(high_value):.1f} to 10+ visits

4. 🆕 NEW CUSTOMER NURTURE ({len(new_customers)} customers)
   → Convert to regulars before they forget you
   • Campaign: 3-email welcome series
   • Offer: 15% off second visit (within 30 days)
   • Content: Menu highlights, chef's story, upcoming events

5. 📅 REACTIVATION ({len(dormant)} dormant customers)
   → Haven't visited in 6+ months
   • Campaign: "What's New at 41 Bistro"
   • Offer: Limited-time comeback offer
   • Highlight: New menu items, renovations, events

📈 PROJECTED IMPACT:
• If 20% of at-risk return: +${at_risk_revenue * 0.2:,.0f}
• If new customers become regulars: +${len(new_customers) * 250:,.0f}
• If high-value increase frequency by 2x: +${sum(g['lifetimeSpend'] for g in high_value):,.0f}
• TOTAL POTENTIAL: +${(at_risk_revenue * 0.2) + (len(new_customers) * 250) + sum(g['lifetimeSpend'] for g in high_value):,.0f} annually
""")

print("\n✅ Analysis complete! Ready to launch targeted campaigns.")
print("\n📝 Next step: Add Anthropic API key to start automated campaigns")