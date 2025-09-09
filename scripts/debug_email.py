#!/usr/bin/env python3
"""
DEBUG EMAIL DELIVERY ISSUES
Check Brevo configuration and test with simpler email
"""

import requests
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   DEBUGGING EMAIL DELIVERY                          ║
╚══════════════════════════════════════════════════════╝
""")

# Check API key
BREVO_API_KEY = os.getenv('BREVO_API_KEY', '')
print(f"\n🔑 API Key: {BREVO_API_KEY[:20]}...{BREVO_API_KEY[-10:]}")

# 1. CHECK ACCOUNT STATUS
print("\n1️⃣ Checking Brevo Account Status...")
headers = {
    'accept': 'application/json',
    'api-key': BREVO_API_KEY
}

try:
    response = requests.get('https://api.brevo.com/v3/account', headers=headers)
    if response.status_code == 200:
        account = response.json()
        print(f"   ✅ Account active")
        print(f"   • Company: {account.get('companyName', 'Not set')}")
        print(f"   • Email credits: {account.get('email', {}).get('credits', 'Unknown')}")
        print(f"   • Plan: {account.get('plan', [{}])[0].get('type', 'Unknown')}")
    else:
        print(f"   ❌ Account check failed: {response.status_code}")
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 2. CHECK SENDER DOMAIN
print("\n2️⃣ Checking Sender Configuration...")
try:
    response = requests.get('https://api.brevo.com/v3/senders', headers=headers)
    if response.status_code == 200:
        senders = response.json()
        print(f"   Found {len(senders.get('senders', []))} configured senders:")
        for sender in senders.get('senders', []):
            print(f"   • {sender.get('email')} - {sender.get('name')}")
            if not sender.get('active'):
                print(f"     ⚠️ NOT ACTIVE - needs verification")
    else:
        print(f"   ❌ Sender check failed")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 3. SEND SIMPLE TEST EMAIL
print("\n3️⃣ Sending Simple Test Email...")

simple_email = {
    'sender': {
        'name': 'Test Sender',
        'email': 'no-reply@brevo.com'  # Using Brevo's default sender
    },
    'to': [
        {
            'email': 'amr522@gmail.com',
            'name': 'Amr Test'
        }
    ],
    'subject': 'Test from 41 Bistro Marketing System',
    'htmlContent': """
    <html>
    <body>
        <h2>Test Email - Please Confirm Receipt</h2>
        <p>This is a simple test email from your 41 Bistro marketing system.</p>
        <p>If you receive this, the email system is working!</p>
        <p>Time sent: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
        <hr>
        <p style="color: #666; font-size: 12px;">
            This is a test from your marketing automation system.
        </p>
    </body>
    </html>
    """
}

try:
    response = requests.post(
        'https://api.brevo.com/v3/smtp/email',
        headers={
            'accept': 'application/json',
            'api-key': BREVO_API_KEY,
            'content-type': 'application/json'
        },
        json=simple_email
    )
    
    if response.status_code == 201:
        result = response.json()
        print(f"   ✅ Test email sent!")
        print(f"   Message ID: {result.get('messageId')}")
        print(f"   Check amr522@gmail.com inbox/spam")
    else:
        print(f"   ❌ Send failed: {response.status_code}")
        print(f"   Error: {response.text}")
        
        # Parse error for common issues
        if 'domain' in response.text.lower():
            print("\n   📌 SOLUTION: Add and verify sender domain in Brevo")
        elif 'credit' in response.text.lower():
            print("\n   📌 SOLUTION: Check email credits in Brevo account")
        elif 'sender' in response.text.lower():
            print("\n   📌 SOLUTION: Verify sender email address")
            
except Exception as e:
    print(f"   ❌ Error: {e}")

# 4. CHECK EMAIL LOGS
print("\n4️⃣ Checking Recent Email Activity...")
try:
    # Get emails sent in last 24 hours
    response = requests.get(
        'https://api.brevo.com/v3/smtp/statistics/events',
        headers=headers,
        params={
            'limit': 10,
            'sort': 'desc'
        }
    )
    
    if response.status_code == 200:
        events = response.json()
        if events.get('events'):
            print(f"   Recent email events:")
            for event in events.get('events', [])[:5]:
                print(f"   • {event.get('date')} - {event.get('email')} - {event.get('event')}")
                if event.get('event') == 'bounced':
                    print(f"     Reason: {event.get('reason', 'Unknown')}")
        else:
            print("   No recent email events found")
    else:
        print(f"   Could not fetch email logs")
except Exception as e:
    print(f"   Error checking logs: {e}")

# 5. COMMON ISSUES & SOLUTIONS
print(f"""
╔══════════════════════════════════════════════════════╗
║   TROUBLESHOOTING GUIDE                             ║
╚══════════════════════════════════════════════════════╝

🔍 COMMON ISSUES:

1. SENDER NOT VERIFIED:
   • Go to: https://app.brevo.com/settings/senders
   • Add: chef@41bistro.com
   • Verify via email confirmation
   
2. DOMAIN NOT AUTHENTICATED:
   • Go to: https://app.brevo.com/settings/senders/domains
   • Add: 41bistro.com
   • Add SPF/DKIM records to DNS
   
3. EMAILS IN SPAM:
   • Check spam/junk folder
   • Add chef@41bistro.com to contacts
   • Improve email content (less promotional)
   
4. ACCOUNT LIMITS:
   • Free tier: 300 emails/day
   • Check: https://app.brevo.com/settings/billing
   
5. API KEY ISSUES:
   • Generate new key at: https://app.brevo.com/settings/keys/api
   • Update in .env file

📝 IMMEDIATE ACTIONS:

1. Check spam folder for test emails
2. Login to Brevo dashboard: https://app.brevo.com
3. Check "Logs" section for delivery status
4. Verify sender domain if needed

🔗 Brevo Dashboard: https://app.brevo.com/email/logs
""")

print("\n✅ Debug check complete!")
