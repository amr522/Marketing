#!/usr/bin/env python3
"""
Extract Customer Data from TOAST Orders
Fetches order details to build customer database
"""

import requests
import json
import os
from datetime import datetime, timedelta
import time

print("""
╔══════════════════════════════════════════════════════╗
║   EXTRACTING CUSTOMER DATA FROM TOAST ORDERS        ║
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
print("✅ Authenticated!")

headers = {
    'Authorization': f'Bearer {access_token}',
    'Toast-Restaurant-External-ID': TOAST_RESTAURANT_GUID,
    'Content-Type': 'application/json'
}

print("\n📅 Fetching orders from last 30 days...")

# Get orders from last 30 days (in 1-hour chunks)
all_order_guids = []
end_time = datetime.utcnow()
start_time = end_time - timedelta(days=30)

current_start = start_time
chunks = 0

while current_start < end_time and chunks < 100:  # Limit to 100 chunks for testing
    current_end = min(current_start + timedelta(minutes=59), end_time)
    
    params = {
        'restaurantGuid': TOAST_RESTAURANT_GUID,
        'startDate': current_start.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
        'endDate': current_end.strftime('%Y-%m-%dT%H:%M:%S.999Z'),
        'pageSize': 100
    }
    
    try:
        resp = requests.get(f"{TOAST_API_URL}/orders/v2/orders", headers=headers, params=params)
        if resp.status_code == 200:
            order_guids = resp.json()
            if order_guids:
                all_order_guids.extend(order_guids)
                chunks += 1
                
                # Show progress
                if chunks % 10 == 0:
                    print(f"   Processed {chunks} time slots, found {len(all_order_guids)} orders...")
    except:
        pass
    
    current_start = current_end + timedelta(seconds=1)

print(f"\n✅ Found {len(all_order_guids)} order GUIDs from last 30 days")

# Now fetch details for each order
print(f"\n📥 Fetching order details (this may take a few minutes)...")

customers = {}
orders_processed = 0
total_sales = 0

for i, order_guid in enumerate(all_order_guids[:200], 1):  # Limit to first 200 for testing
    try:
        # Fetch order details
        resp = requests.get(f"{TOAST_API_URL}/orders/v2/orders/{order_guid}", headers=headers)
        
        if resp.status_code == 200:
            order = resp.json()
            orders_processed += 1
            
            # Extract customer info from checks
            if 'checks' in order:
                for check in order['checks']:
                    # Get guest info
                    guest = check.get('customer') or {}
                    
                    # Look for email/phone
                    email = guest.get('email')
                    phone = guest.get('phone') or guest.get('phoneNumber')
                    first_name = guest.get('firstName', '')
                    last_name = guest.get('lastName', '')
                    
                    # Also check tab name
                    if not first_name and 'tabName' in check:
                        tab_name = check.get('tabName', '')
                        if tab_name and ' ' in tab_name:
                            parts = tab_name.split(' ', 1)
                            first_name = parts[0]
                            last_name = parts[1] if len(parts) > 1 else ''
                    
                    # Calculate check amount
                    amount = check.get('totalAmount', 0)
                    if amount:
                        total_sales += amount / 100
                    
                    # Store customer if we have contact info
                    if email or phone or (first_name and last_name):
                        key = email or phone or f"{first_name}_{last_name}"
                        
                        if key not in customers:
                            customers[key] = {
                                'firstName': first_name,
                                'lastName': last_name,
                                'email': email,
                                'phone': phone,
                                'orders': 0,
                                'totalSpent': 0,
                                'firstVisit': order.get('openedDate', ''),
                                'lastVisit': order.get('openedDate', ''),
                                'visitTimes': []
                            }
                        
                        customers[key]['orders'] += 1
                        customers[key]['totalSpent'] += amount / 100
                        
                        # Track visit time
                        visit_date = order.get('openedDate', '')
                        if visit_date:
                            customers[key]['visitTimes'].append(visit_date)
                            customers[key]['lastVisit'] = visit_date
            
            # Show progress
            if i % 10 == 0:
                print(f"   Processed {i}/{min(200, len(all_order_guids))} orders, found {len(customers)} customers...")
                
    except Exception as e:
        pass
    
    # Small delay to avoid rate limiting
    if i % 50 == 0:
        time.sleep(1)

print(f"\n✅ Processed {orders_processed} orders")

# Display results
print("\n" + "="*60)
print("📊 CUSTOMER DATABASE EXTRACTED")
print("="*60)
print(f"Total Unique Customers: {len(customers)}")
print(f"Total Sales Processed: ${total_sales:,.2f}")

if customers:
    # Sort by total spent
    sorted_customers = sorted(customers.values(), key=lambda x: x['totalSpent'], reverse=True)
    
    print("\n🏆 TOP 10 CUSTOMERS BY REVENUE:")
    for i, customer in enumerate(sorted_customers[:10], 1):
        name = f"{customer['firstName']} {customer['lastName']}".strip() or "Guest"
        print(f"\n{i}. {name}")
        if customer['email']:
            print(f"   📧 {customer['email']}")
        if customer['phone']:
            print(f"   📱 {customer['phone']}")
        print(f"   💰 ${customer['totalSpent']:,.2f} ({customer['orders']} orders)")
    
    # Segment by visit patterns
    lunch_customers = []
    dinner_customers = []
    
    for customer in customers.values():
        lunch_visits = 0
        dinner_visits = 0
        
        for visit_time in customer['visitTimes']:
            try:
                dt = datetime.fromisoformat(visit_time.replace('Z', '+00:00').split('+')[0])
                hour = (dt.hour - 4) % 24  # Convert UTC to EST
                
                if 11 <= hour < 16:
                    lunch_visits += 1
                elif 17 <= hour < 22:
                    dinner_visits += 1
            except:
                pass
        
        if lunch_visits > dinner_visits:
            lunch_customers.append(customer)
        elif dinner_visits > 0:
            dinner_customers.append(customer)
    
    print(f"\n🍽️ CUSTOMER SEGMENTS:")
    print(f"   Lunch Regulars: {len(lunch_customers)} customers")
    print(f"   Dinner Regulars: {len(dinner_customers)} customers")
    
    # Save to CSV
    print("\n💾 Saving customer database...")
    with open('41bistro_customers.csv', 'w') as f:
        f.write("First Name,Last Name,Email,Phone,Orders,Total Spent,Segment\n")
        
        for customer in sorted_customers:
            segment = "Unknown"
            
            # Determine segment
            lunch_visits = sum(1 for v in customer['visitTimes'] if v)
            if customer in lunch_customers:
                segment = "Lunch"
            elif customer in dinner_customers:
                segment = "Dinner"
            
            f.write(f'"{customer["firstName"]}","{customer["lastName"]}","{customer["email"] or ""}","{customer["phone"] or ""}",{customer["orders"]},{customer["totalSpent"]:.2f},{segment}\n')
    
    print("   ✅ Saved to 41bistro_customers.csv")
    
    # Email list for marketing
    email_count = len([c for c in customers.values() if c['email']])
    phone_count = len([c for c in customers.values() if c['phone']])
    
    print(f"\n📧 MARKETING REACH:")
    print(f"   Customers with email: {email_count}")
    print(f"   Customers with phone: {phone_count}")
    
    if email_count > 0:
        # Save email list
        with open('email_list.txt', 'w') as f:
            for customer in sorted_customers:
                if customer['email']:
                    f.write(f"{customer['email']}\n")
        print(f"   ✅ Email list saved to email_list.txt")

else:
    print("\n⚠️ No customer data extracted")
    print("   The orders might not contain guest information")
    print("   You may need to export from TOAST dashboard")

print("\n✅ Customer extraction complete!")