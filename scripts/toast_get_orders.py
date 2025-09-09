#!/usr/bin/env python3
"""
Get TOAST Orders and Customer Data
Fetches orders in 1-hour chunks to comply with API limits
"""

import requests
import json
from datetime import datetime, timedelta
import os

print("""
╔══════════════════════════════════════════════════════╗
║   TOAST ORDERS & CUSTOMERS REPORT                   ║
╚══════════════════════════════════════════════════════╝
""")

# Load credentials
env_vars = {}
if os.path.exists('.env'):
    with open('.env', 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                env_vars[key] = value

TOAST_API_URL = env_vars.get('TOAST_API_URL', 'https://ws-api.toasttab.com')
TOAST_CLIENT_ID = env_vars.get('TOAST_CLIENT_ID')
TOAST_CLIENT_SECRET = env_vars.get('TOAST_CLIENT_SECRET')
TOAST_RESTAURANT_GUID = env_vars.get('TOAST_RESTAURANT_GUID')

# Authenticate
print("🔐 Authenticating...")
auth_url = f"{TOAST_API_URL}/authentication/v1/authentication/login"
auth_data = {
    'userAccessType': 'TOAST_MACHINE_CLIENT',
    'clientId': TOAST_CLIENT_ID,
    'clientSecret': TOAST_CLIENT_SECRET
}

response = requests.post(auth_url, json=auth_data, headers={'Content-Type': 'application/json'})
if response.status_code != 200:
    print(f"❌ Authentication failed")
    exit(1)

auth_response = response.json()
access_token = auth_response['token']['accessToken']
print("✅ Authenticated successfully!")

headers = {
    'Authorization': f'Bearer {access_token}',
    'Toast-Restaurant-External-ID': TOAST_RESTAURANT_GUID,
    'Content-Type': 'application/json'
}

# Fetch orders from last 3 days (in 1-hour chunks)
all_orders = []
customers = {}
total_sales = 0

end_time = datetime.utcnow()
start_time = end_time - timedelta(days=3)

print(f"\n📅 Fetching orders from {start_time.strftime('%Y-%m-%d')} to {end_time.strftime('%Y-%m-%d')}")
print("   (Processing in 1-hour chunks due to API limits...)\n")

current_start = start_time
chunks_processed = 0

while current_start < end_time:
    current_end = min(current_start + timedelta(minutes=59), end_time)
    
    start_str = current_start.strftime('%Y-%m-%dT%H:%M:%S.000Z')
    end_str = current_end.strftime('%Y-%m-%dT%H:%M:%S.999Z')
    
    url = f"{TOAST_API_URL}/orders/v2/orders"
    params = {
        'restaurantGuid': TOAST_RESTAURANT_GUID,
        'startDate': start_str,
        'endDate': end_str,
        'pageSize': 100
    }
    
    try:
        resp = requests.get(url, headers=headers, params=params)
        if resp.status_code == 200:
            orders = resp.json()
            if orders:
                all_orders.extend(orders)
                chunks_processed += 1
                print(f"   ✓ {current_start.strftime('%m/%d %I%p')}: Found {len(orders)} orders")
                
                # Process each order
                for order in orders:
                    # Calculate total
                    amount = order.get('totalAmount', 0)
                    if amount:
                        total_sales += amount / 100
                    
                    # Extract customer info
                    guest_info = order.get('guestInfo', {})
                    if guest_info:
                        email = guest_info.get('email')
                        phone = guest_info.get('phone')
                        first_name = guest_info.get('firstName', '')
                        last_name = guest_info.get('lastName', '')
                        
                        if email or phone:
                            key = email or phone
                            if key not in customers:
                                customers[key] = {
                                    'firstName': first_name,
                                    'lastName': last_name,
                                    'email': email,
                                    'phone': phone,
                                    'orders': 0,
                                    'totalSpent': 0,
                                    'lastVisit': order.get('createdDate', '')
                                }
                            customers[key]['orders'] += 1
                            customers[key]['totalSpent'] += amount / 100
    except Exception as e:
        print(f"   ⚠️ Error at {current_start.strftime('%m/%d %I%p')}: {e}")
    
    current_start = current_end + timedelta(seconds=1)
    
    # Show progress every 10 chunks
    if chunks_processed % 10 == 0 and chunks_processed > 0:
        print(f"   ... processed {chunks_processed} time slots ...")

print(f"\n✅ Processed {chunks_processed} time chunks")

# Display results
print("\n" + "="*60)
print("📊 SALES SUMMARY (Last 3 Days)")
print("="*60)
print(f"Total Orders: {len(all_orders)}")
print(f"Total Sales: ${total_sales:,.2f}")
if all_orders:
    print(f"Average Order: ${total_sales/len(all_orders):,.2f}")

print("\n" + "="*60)
print("👥 CUSTOMER DATABASE")
print("="*60)
print(f"Total Unique Customers: {len(customers)}")

if customers:
    # Sort by total spent
    sorted_customers = sorted(customers.values(), key=lambda x: x['totalSpent'], reverse=True)
    
    print("\n📈 Top 10 Customers by Revenue:")
    for i, customer in enumerate(sorted_customers[:10], 1):
        name = f"{customer['firstName']} {customer['lastName']}".strip() or "Guest"
        print(f"\n{i}. {name}")
        if customer['email']:
            print(f"   Email: {customer['email']}")
        if customer['phone']:
            print(f"   Phone: {customer['phone']}")
        print(f"   Orders: {customer['orders']} | Total: ${customer['totalSpent']:,.2f}")
    
    # Save to CSV
    print("\n💾 Saving customer database...")
    with open('toast_customers.csv', 'w') as f:
        f.write("First Name,Last Name,Email,Phone,Orders,Total Spent,Last Visit\n")
        for customer in sorted_customers:
            f.write(f"{customer['firstName']},{customer['lastName']},{customer['email'] or ''},{customer['phone'] or ''},{customer['orders']},{customer['totalSpent']:.2f},{customer['lastVisit']}\n")
    print("   ✅ Saved to toast_customers.csv")
    
    # Segment customers
    lunch_customers = []
    dinner_customers = []
    
    for customer in customers.values():
        if customer['lastVisit']:
            try:
                visit_time = datetime.fromisoformat(customer['lastVisit'].replace('Z', '+00:00'))
                hour = (visit_time.hour - 4) % 24  # Convert UTC to EST
                if 11 <= hour < 16:
                    lunch_customers.append(customer)
                elif 17 <= hour < 22:
                    dinner_customers.append(customer)
            except:
                pass
    
    print(f"\n🍽️ Customer Segments:")
    print(f"   Lunch regulars: {len(lunch_customers)}")
    print(f"   Dinner regulars: {len(dinner_customers)}")
    
else:
    print("\n⚠️ No customer data found in orders")

print("\n✅ Report complete!")
print(f"   • Found {len(all_orders)} orders totaling ${total_sales:,.2f}")
print(f"   • Found {len(customers)} unique customers")
print(f"   • Data saved to toast_customers.csv")