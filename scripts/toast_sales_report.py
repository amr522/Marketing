#!/usr/bin/env python3
"""
TOAST Sales and Customer Report
Gets sales data and customer contacts from the last 3 days
"""

import requests
import json
from datetime import datetime, timedelta
import os

print("""
╔══════════════════════════════════════════════════════╗
║   TOAST SALES & CUSTOMER REPORT                     ║
║   Last 3 Days Analysis                              ║
╚══════════════════════════════════════════════════════╝
""")

# Load credentials from .env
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

if not TOAST_CLIENT_ID or not TOAST_CLIENT_SECRET:
    print("❌ TOAST credentials not found in .env")
    exit(1)

# Step 1: Authenticate
print("🔐 Authenticating with TOAST...")
auth_url = f"{TOAST_API_URL}/authentication/v1/authentication/login"
auth_data = {
    'userAccessType': 'TOAST_MACHINE_CLIENT',
    'clientId': TOAST_CLIENT_ID,
    'clientSecret': TOAST_CLIENT_SECRET
}

try:
    response = requests.post(auth_url, json=auth_data, headers={'Content-Type': 'application/json'})
    
    if response.status_code != 200:
        print(f"❌ Authentication failed: {response.status_code}")
        print(response.text)
        exit(1)
    
    auth_response = response.json()
    access_token = auth_response.get('token') or auth_response.get('accessToken')
    
    if not access_token:
        # If token is not in expected fields, try to use the whole response
        access_token = json.dumps(auth_response)
    
    print("✅ Authentication successful!")
    
    # Create headers for API requests
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',
        'Toast-Restaurant-External-ID': env_vars.get('TOAST_RESTAURANT_GUID', '')
    }
    
    # Step 2: Get Restaurant Info
    print("\n📊 Getting restaurant information...")
    
    # Try to get restaurants list first
    restaurants_url = f"{TOAST_API_URL}/restaurants/v1/groups"
    restaurants_resp = requests.get(restaurants_url, headers=headers)
    
    restaurant_guid = None
    location_guid = None
    
    if restaurants_resp.status_code == 200:
        try:
            restaurants = restaurants_resp.json()
            if restaurants and len(restaurants) > 0:
                # Get first restaurant
                restaurant = restaurants[0] if isinstance(restaurants, list) else restaurants
                restaurant_guid = restaurant.get('guid') or restaurant.get('restaurantGuid')
                print(f"   Found restaurant: {restaurant.get('name', 'Unknown')}")
                print(f"   GUID: {restaurant_guid}")
                
                # Get locations
                if restaurant.get('locations'):
                    location = restaurant['locations'][0]
                    location_guid = location.get('guid') or location.get('locationGuid')
                    print(f"   Location: {location.get('name', 'Unknown')}")
                    print(f"   Location GUID: {location_guid}")
        except:
            print("   Could not parse restaurant info")
    
    # Use restaurant GUID from env if not found
    if not restaurant_guid:
        restaurant_guid = env_vars.get('TOAST_RESTAURANT_GUID', '')
        location_guid = env_vars.get('TOAST_LOCATION_ID', '')
    
    # Step 3: Get Sales Data (Orders) from last 3 days
    print("\n💰 Getting sales data from last 3 days...")
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=3)
    
    # Format dates for API
    start_date_str = start_date.strftime('%Y-%m-%dT00:00:00.000Z')
    end_date_str = end_date.strftime('%Y-%m-%dT23:59:59.999Z')
    
    print(f"   Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # Try Orders endpoint
    orders_url = f"{TOAST_API_URL}/orders/v2/orders"
    orders_params = {
        'startDate': start_date_str,
        'endDate': end_date_str,
        'pageSize': 100
    }
    
    if restaurant_guid:
        headers['Toast-Restaurant-External-ID'] = restaurant_guid
    
    orders_resp = requests.get(orders_url, headers=headers, params=orders_params)
    
    total_sales = 0
    order_count = 0
    customers = {}
    
    if orders_resp.status_code == 200:
        try:
            orders_data = orders_resp.json()
            orders = orders_data if isinstance(orders_data, list) else orders_data.get('orders', [])
            
            for order in orders:
                order_count += 1
                
                # Calculate order total
                total = order.get('total', 0) or order.get('amount', 0)
                if isinstance(total, dict):
                    total = total.get('amount', 0)
                total_sales += total / 100  # Convert cents to dollars
                
                # Extract customer info
                customer = order.get('customer', {})
                if customer:
                    email = customer.get('email')
                    phone = customer.get('phone')
                    name = f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip()
                    
                    if email or phone:
                        customer_key = email or phone
                        if customer_key not in customers:
                            customers[customer_key] = {
                                'name': name,
                                'email': email,
                                'phone': phone,
                                'orders': 0,
                                'total_spent': 0
                            }
                        customers[customer_key]['orders'] += 1
                        customers[customer_key]['total_spent'] += total / 100
            
            print(f"\n📈 SALES SUMMARY (Last 3 Days)")
            print(f"   Total Orders: {order_count}")
            print(f"   Total Sales: ${total_sales:,.2f}")
            print(f"   Average Order: ${total_sales/order_count:,.2f}" if order_count > 0 else "   No orders")
            
        except Exception as e:
            print(f"   Error parsing orders: {e}")
    else:
        print(f"   Could not retrieve orders: {orders_resp.status_code}")
        if orders_resp.text:
            print(f"   Response: {orders_resp.text[:200]}")
    
    # Step 4: Get Customer Contacts
    print("\n👥 Getting customer contacts...")
    
    # Try CRM/Loyalty endpoint
    customers_url = f"{TOAST_API_URL}/crm/v1/customers"
    customers_params = {
        'pageSize': 100
    }
    
    customers_resp = requests.get(customers_url, headers=headers, params=customers_params)
    
    if customers_resp.status_code == 200:
        try:
            crm_data = customers_resp.json()
            crm_customers = crm_data if isinstance(crm_data, list) else crm_data.get('customers', [])
            
            for customer in crm_customers:
                email = customer.get('email')
                phone = customer.get('phone')
                
                if email or phone:
                    customer_key = email or phone
                    if customer_key not in customers:
                        customers[customer_key] = {
                            'name': f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip(),
                            'email': email,
                            'phone': phone,
                            'orders': 0,
                            'total_spent': 0
                        }
        except Exception as e:
            print(f"   Error parsing CRM data: {e}")
    
    # Display customer summary
    if customers:
        print(f"\n📋 CUSTOMER CONTACTS FOUND: {len(customers)}")
        print("\n   Top Customers (by spending):")
        
        # Sort by total spent
        sorted_customers = sorted(customers.values(), key=lambda x: x['total_spent'], reverse=True)
        
        for i, customer in enumerate(sorted_customers[:10], 1):
            print(f"\n   {i}. {customer['name'] or 'Unknown'}")
            if customer['email']:
                print(f"      Email: {customer['email']}")
            if customer['phone']:
                print(f"      Phone: {customer['phone']}")
            if customer['orders'] > 0:
                print(f"      Orders: {customer['orders']} | Spent: ${customer['total_spent']:,.2f}")
        
        # Save to CSV for easy use
        print("\n💾 Saving customer data to customers.csv...")
        with open('customers.csv', 'w') as f:
            f.write("Name,Email,Phone,Orders,Total Spent\n")
            for customer in sorted_customers:
                f.write(f"{customer['name']},{customer['email'] or ''},{customer['phone'] or ''},{customer['orders']},{customer['total_spent']:.2f}\n")
        print("   ✅ Saved to customers.csv")
    else:
        print("\n⚠️ No customer contacts found")
        print("   This might be due to API permissions or no recent orders")
    
    # Step 5: Try alternate endpoints
    print("\n🔍 Checking available API endpoints...")
    
    # Test different endpoints to see what's accessible
    test_endpoints = [
        ('Config', f"{TOAST_API_URL}/config/v2/restaurantInfo"),
        ('Menus', f"{TOAST_API_URL}/config/v2/menus"),
        ('Tables', f"{TOAST_API_URL}/config/v2/tables"),
        ('Employees', f"{TOAST_API_URL}/labor/v1/employees"),
        ('Reports', f"{TOAST_API_URL}/reports/v1/reports")
    ]
    
    print("\n   Available endpoints:")
    for name, url in test_endpoints:
        test_resp = requests.get(url, headers=headers)
        if test_resp.status_code == 200:
            print(f"   ✅ {name}: Accessible")
        elif test_resp.status_code == 403:
            print(f"   🔒 {name}: Permission denied")
        elif test_resp.status_code == 401:
            print(f"   🔑 {name}: Authentication required")
        else:
            print(f"   ❌ {name}: Error {test_resp.status_code}")
    
    print("\n" + "="*60)
    print("📊 REPORT COMPLETE")
    print("="*60)
    
    if order_count > 0 or len(customers) > 0:
        print("\n✅ Successfully retrieved data from TOAST!")
        print(f"   • Found {order_count} orders totaling ${total_sales:,.2f}")
        print(f"   • Found {len(customers)} customer contacts")
        print(f"   • Data saved to customers.csv")
    else:
        print("\n⚠️ Limited data retrieved")
        print("   This could be due to:")
        print("   1. No recent orders in the last 3 days")
        print("   2. API permissions need to be configured")
        print("   3. Restaurant/Location GUID needed")
        print("\n   Contact TOAST support to enable full API access")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Verify credentials are correct")
    print("2. Check API permissions in TOAST dashboard")
    print("3. Ensure restaurant has API access enabled")