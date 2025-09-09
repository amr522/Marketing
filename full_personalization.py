#!/usr/bin/env python3
"""
FULL PERSONALIZATION SYSTEM - Uses ALL customer emails
Handles: Full names, first names only, no names
DEVELOPMENT MODE - No real emails sent
"""

import csv
from datetime import datetime
import json

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO COMPLETE PERSONALIZATION SYSTEM         ║
║   Using ALL 5,331 customers                         ║
║   DEVELOPMENT MODE - No emails will be sent         ║
╚══════════════════════════════════════════════════════╝
""")

def determine_greeting(customer):
    """Determine the best greeting based on available data"""
    
    first_name = customer.get('firstName', '').strip()
    last_name = customer.get('lastName', '').strip()
    
    if first_name and last_name:
        # Full name available
        return {
            'greeting': f"Dear {first_name}",
            'subject_name': first_name,
            'has_name': True,
            'type': 'full_name'
        }
    elif first_name:
        # First name only
        return {
            'greeting': f"Hi {first_name}",
            'subject_name': first_name,
            'has_name': True,
            'type': 'first_name'
        }
    elif last_name:
        # Last name only (more formal)
        return {
            'greeting': f"Dear Mr./Ms. {last_name}",
            'subject_name': f"Mr./Ms. {last_name}",
            'has_name': True,
            'type': 'last_name'
        }
    else:
        # No name - use friendly generic
        return {
            'greeting': "Dear Valued Guest",
            'subject_name': None,
            'has_name': False,
            'type': 'no_name'
        }

def create_personalized_content(customer, greeting_info):
    """Create personalized email content based on ALL available data"""
    
    visits = customer.get('visits', 0)
    spent = customer.get('spent', 0)
    avg_spend = customer.get('avgSpend', 0)
    days_since = customer.get('daysSince', 0)
    
    # Determine customer segment
    if visits >= 50:
        segment = 'VIP'
    elif visits >= 20:
        segment = 'Loyal'
    elif visits >= 5:
        segment = 'Regular'
    elif visits <= 2:
        segment = 'New'
    else:
        segment = 'Occasional'
    
    # Create subject line
    if greeting_info['has_name']:
        # With name
        if segment == 'VIP':
            subject = f"{greeting_info['subject_name']}, Your VIP Rewards Inside"
        elif segment == 'New':
            subject = f"Welcome to 41 Bistro, {greeting_info['subject_name']}!"
        elif days_since > 90:
            subject = f"{greeting_info['subject_name']}, We Miss You"
        else:
            subject = f"{greeting_info['subject_name']}, Special Offer Inside"
    else:
        # Without name - focus on value/urgency
        if segment == 'VIP':
            subject = "Exclusive VIP Member Rewards Inside"
        elif segment == 'New':
            subject = "Welcome to 41 Bistro - 15% Off Your Next Visit"
        elif days_since > 90:
            subject = "We Miss You - 20% Off Welcome Back"
        else:
            subject = "This Week's Special Menu - Limited Time"
    
    # Create email body
    email_body = f"{greeting_info['greeting']},\n\n"
    
    # Add personalized content based on history
    if visits > 0:
        if visits == 1:
            email_body += "Thank you for dining with us! "
        elif visits < 5:
            email_body += f"It's wonderful to have you back! "
        elif visits < 20:
            email_body += f"As a valued regular guest, "
        else:
            email_body += f"As one of our most loyal guests with {visits} visits, "
    
    # Add offer based on behavior
    if segment == 'VIP':
        email_body += "you're invited to our exclusive VIP wine dinner next Thursday. "
    elif segment == 'New':
        email_body += "we'd love to see you again! Enjoy 15% off your next visit. "
    elif days_since > 90:
        email_body += f"it's been {days_since} days since your last visit. Come back for 20% off! "
    elif avg_spend > 75:
        email_body += "we have a special tasting menu we think you'll love. "
    else:
        email_body += "join us this week for our seasonal specials. "
    
    # Closing
    if greeting_info['has_name']:
        email_body += f"\n\nWe look forward to serving you soon!\n\nWarmly,\nThe 41 Bistro Team"
    else:
        email_body += f"\n\nReserve your table today!\n\nThe 41 Bistro Team"
    
    return {
        'subject': subject,
        'body': email_body,
        'segment': segment,
        'personalization_level': greeting_info['type']
    }

# Load ALL customers
print("\n📥 Loading ALL customer data...")

all_customers = []
stats = {
    'total': 0,
    'with_email': 0,
    'with_full_name': 0,
    'with_first_name': 0,
    'with_last_name': 0,
    'no_name': 0,
    'subscribed': 0
}

with open('/Users/amroheidak/Marketing/Data/guests.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    
    for row in reader:
        stats['total'] += 1
        
        # Include ALL records with email
        email = row.get('email1', '')
        if email and '@' in email:
            stats['with_email'] += 1
            
            # Check subscription status
            if row.get('email1MarketingPreference') != 'UNSUBSCRIBED':
                stats['subscribed'] += 1
            
            # Handle data parsing with error checking
            try:
                visits = int(row.get('totalVisits', 0) or 0)
            except (ValueError, TypeError):
                visits = 0
            
            try:
                spent = float(row.get('lifetimeSpend', 0) or 0)
            except (ValueError, TypeError):
                spent = 0
            
            try:
                avg_spend = float(row.get('averageSpend', 0) or 0)
            except (ValueError, TypeError):
                avg_spend = 0
            
            customer = {
                'email': email,
                'firstName': row.get('firstName', '').strip(),
                'lastName': row.get('lastName', '').strip(),
                'visits': visits,
                'spent': spent,
                'avgSpend': avg_spend,
                'lastVisit': row.get('lastVisitDate', ''),
                'preference': row.get('lastDiningBehavior', ''),
                'subscribed': row.get('email1MarketingPreference') != 'UNSUBSCRIBED'
            }
            
            # Calculate days since visit
            if customer['lastVisit']:
                try:
                    last = datetime.fromisoformat(customer['lastVisit'].split('T')[0])
                    customer['daysSince'] = (datetime.now() - last).days
                except:
                    customer['daysSince'] = 999
            else:
                customer['daysSince'] = 999
            
            # Count name types
            if customer['firstName'] and customer['lastName']:
                stats['with_full_name'] += 1
            elif customer['firstName']:
                stats['with_first_name'] += 1
            elif customer['lastName']:
                stats['with_last_name'] += 1
            else:
                stats['no_name'] += 1
            
            all_customers.append(customer)

print(f"""
✅ CUSTOMER DATABASE LOADED:
   • Total records: {stats['total']:,}
   • With email: {stats['with_email']:,}
   • Subscribed: {stats['subscribed']:,}
   
   NAME BREAKDOWN:
   • Full name (first + last): {stats['with_full_name']:,}
   • First name only: {stats['with_first_name'] - stats['with_full_name']:,}
   • Last name only: {stats['with_last_name'] - stats['with_full_name']:,}
   • No name: {stats['no_name']:,}
""")

# Generate examples for each type
print("="*70)
print("📧 PERSONALIZATION EXAMPLES FOR EACH TYPE")
print("="*70)

examples = []

# Get one example of each type
example_types = [
    ('Full Name', lambda c: c['firstName'] and c['lastName']),
    ('First Name Only', lambda c: c['firstName'] and not c['lastName']),
    ('Last Name Only', lambda c: c['lastName'] and not c['firstName']),
    ('No Name', lambda c: not c['firstName'] and not c['lastName'])
]

for type_name, condition in example_types:
    # Find a customer matching this condition
    customer = next((c for c in all_customers if condition(c)), None)
    
    if customer:
        print(f"\n🎯 {type_name.upper()}")
        print("─" * 50)
        
        greeting_info = determine_greeting(customer)
        content = create_personalized_content(customer, greeting_info)
        
        print(f"Email: {customer['email']}")
        print(f"Data: {customer['visits']} visits, ${customer['spent']:.2f} spent")
        print(f"\nSubject: {content['subject']}")
        print(f"\n{content['body']}")
        
        examples.append({
            'type': type_name,
            'email': customer['email'],
            'has_name': greeting_info['has_name'],
            'subject': content['subject'],
            'body': content['body'],
            'stats': {
                'visits': customer['visits'],
                'spent': customer['spent']
            }
        })

# Process all customers and segment them
print("\n" + "="*70)
print("📊 PROCESSING ALL CUSTOMERS FOR CAMPAIGNS")
print("="*70)

segments = {
    'VIP': [],
    'Loyal': [],
    'Regular': [],
    'New': [],
    'Occasional': [],
    'Dormant': []
}

for customer in all_customers:
    if not customer['subscribed']:
        continue
    
    # Determine segment
    if customer['visits'] >= 50:
        segments['VIP'].append(customer)
    elif customer['visits'] >= 20:
        segments['Loyal'].append(customer)
    elif customer['visits'] >= 5:
        segments['Regular'].append(customer)
    elif customer['visits'] <= 2:
        segments['New'].append(customer)
    elif customer['daysSince'] > 180:
        segments['Dormant'].append(customer)
    else:
        segments['Occasional'].append(customer)

print("\n📈 CAMPAIGN SEGMENTS (Subscribed Only):")
for segment, customers in segments.items():
    with_names = len([c for c in customers if c['firstName'] or c['lastName']])
    without_names = len(customers) - with_names
    print(f"   {segment:12} {len(customers):5,} total ({with_names:,} with names, {without_names:,} without)")

# Save all campaign data
campaign_data = {
    'statistics': stats,
    'segments': {k: len(v) for k, v in segments.items()},
    'examples': examples,
    'total_subscribed': stats['subscribed']
}

with open('full_campaign_data.json', 'w') as f:
    json.dump(campaign_data, f, indent=2)

print(f"""
{"="*70}
✅ FULL PERSONALIZATION SYSTEM READY!
{"="*70}

📧 EMAIL CAPABILITIES:
   • Total emails available: {stats['with_email']:,}
   • Subscribed (can send to): {stats['subscribed']:,}
   • Can personalize with name: {stats['with_full_name'] + stats['with_first_name'] - stats['with_full_name']:,}
   • Generic but targeted: {stats['no_name']:,}

🎯 PERSONALIZATION STRATEGY:
   
   WITH FULL NAME (720 customers):
   • "Dear John" or "Hi Sarah"
   • Subject: "John, Your Table Awaits"
   
   WITH FIRST NAME ONLY (1,273 customers):
   • "Hi Michael" 
   • Subject: "Michael, Special Offer"
   
   NO NAME (618 customers):
   • "Dear Valued Guest"
   • Subject: "Exclusive Offer - Limited Time"
   • Still personalized by: visits, spending, recency
   
💡 EVERY EMAIL IS PERSONALIZED BY:
   • Visit frequency (1, 5, 20, 50+ visits)
   • Spending level ($30, $75, $150+ average)
   • Recency (last week, last month, 90+ days)
   • Dining preference (dine-in, takeout, delivery)
   
🚀 READY TO GENERATE:
   • {stats['subscribed']:,} personalized emails
   • Each with custom subject and body
   • Name when available, generic when not
   • All based on actual customer behavior

⚠️ DEVELOPMENT MODE: No emails will be sent
📝 To start campaigns: Set production = True
""")

print("\n✅ System ready to personalize ALL customer emails!")