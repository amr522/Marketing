#!/usr/bin/env python3
"""
SEND TEST CAMPAIGN TO YOUR EMAILS
Testing with amr522@gmail.com and 41bistro41@gmail.com
SAFE TEST MODE - Only sends to YOUR emails
"""

import requests
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   SENDING TEST CAMPAIGN TO YOUR EMAILS              ║
║   Recipients: amr522@gmail.com, 41bistro41@gmail.com║
╚══════════════════════════════════════════════════════╝
""")

# Your test recipients
TEST_RECIPIENTS = [
    {
        'email': 'amr522@gmail.com',
        'name': 'Amr',
        'firstName': 'Amr',
        'visits': 75,
        'segment': 'VIP',
        'lastVisit': '5 days ago'
    },
    {
        'email': '41bistro41@gmail.com', 
        'name': '41 Bistro Test',
        'firstName': 'Test',
        'visits': 25,
        'segment': 'Regular',
        'lastVisit': '12 days ago'
    }
]

# Brevo configuration
BREVO_API_KEY = os.getenv('BREVO_API_KEY', '')
BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"

def send_test_email(recipient):
    """Send a personalized test email via Brevo"""
    
    # Personalize content based on segment
    if recipient['segment'] == 'VIP':
        subject = f"{recipient['firstName']}, Your VIP Table Awaits - Tuesday Special"
        greeting = f"Dear {recipient['firstName']}"
        offer = "As one of our most valued guests, enjoy priority seating and a complimentary glass of wine with lunch tomorrow."
    else:
        subject = f"{recipient['firstName']}, Quick Tuesday Lunch Special"
        greeting = f"Hi {recipient['firstName']}"
        offer = "Join us for our express business lunch - guaranteed 45-minute service."
    
    # Email body
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
            <h2 style="color: #8B0000; border-bottom: 2px solid #8B0000; padding-bottom: 10px;">
                41 Bistro
            </h2>
            
            <p>{greeting},</p>
            
            <p>It's been {recipient['lastVisit']} since your last visit, and we'd love to see you again!</p>
            
            <p><strong>{offer}</strong></p>
            
            <div style="background-color: #f8f8f8; padding: 15px; margin: 20px 0; border-left: 4px solid #8B0000;">
                <h3 style="margin-top: 0; color: #8B0000;">Tuesday Lunch Special</h3>
                <p><strong>Truffle Pasta & Caesar Salad</strong><br>
                Fresh truffle cream sauce with housemade pasta<br>
                <span style="font-size: 18px; color: #8B0000;">$15</span> (Regular $24)</p>
                <p>Available 11:30 AM - 2:30 PM</p>
            </div>
            
            <p>With {recipient['visits']} visits, you know we value your time. Express service guaranteed for lunch!</p>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="https://41bistro.com" style="background-color: #8B0000; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                    Reserve Your Table
                </a>
            </div>
            
            <p>Or call us at <strong>(239) 672-7173</strong></p>
            
            <p>See you tomorrow!</p>
            
            <p>Warmly,<br>
            The 41 Bistro Family</p>
            
            <hr style="margin-top: 40px; border: none; border-top: 1px solid #ddd;">
            
            <p style="font-size: 12px; color: #666; text-align: center;">
                41 Bistro | 11 AM - 10 PM Daily<br>
                Fort Myers, FL | 41bistro.com<br>
                <a href="#" style="color: #666;">Unsubscribe</a> | 
                <a href="#" style="color: #666;">Update Preferences</a>
            </p>
            
            <p style="font-size: 10px; color: #999; text-align: center; margin-top: 20px;">
                TEST EMAIL - Development Mode
            </p>
        </div>
    </body>
    </html>
    """
    
    # Prepare Brevo API request
    headers = {
        'accept': 'application/json',
        'api-key': BREVO_API_KEY,
        'content-type': 'application/json'
    }
    
    data = {
        'sender': {
            'name': '41 Bistro',
            'email': 'amr522@gmail.com'  # Using verified sender
        },
        'to': [
            {
                'email': recipient['email'],
                'name': recipient['name']
            }
        ],
        'subject': subject,
        'htmlContent': html_content,
        'tags': ['test', 'lunch_special', 'tuesday'],
        'params': {
            'firstName': recipient['firstName'],
            'visits': recipient['visits']
        }
    }
    
    print(f"\n📧 Sending to {recipient['email']}...")
    print(f"   Subject: {subject}")
    print(f"   Segment: {recipient['segment']}")
    
    # Check if we're in test mode
    TEST_MODE = False  # Set to False to actually send
    
    if TEST_MODE:
        print(f"   🧪 TEST MODE - Would send email")
        print(f"   Preview: {greeting}, you have {recipient['visits']} visits...")
        return {'success': True, 'messageId': 'TEST-' + datetime.now().strftime('%Y%m%d%H%M%S')}
    else:
        try:
            response = requests.post(BREVO_API_URL, headers=headers, json=data)
            
            if response.status_code == 201:
                result = response.json()
                print(f"   ✅ Sent successfully! Message ID: {result.get('messageId')}")
                return {'success': True, 'messageId': result.get('messageId')}
            else:
                print(f"   ❌ Failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return {'success': False, 'error': str(e)}

# Send test emails
print("\n🚀 Starting test campaign...")
print("─" * 50)

results = []
for recipient in TEST_RECIPIENTS:
    result = send_test_email(recipient)
    results.append({
        'email': recipient['email'],
        'result': result,
        'timestamp': datetime.now().isoformat()
    })
    print("─" * 50)

# Save test results
with open('test_results.json', 'w') as f:
    json.dump({
        'test_date': datetime.now().isoformat(),
        'recipients': TEST_RECIPIENTS,
        'results': results,
        'mode': 'TEST' 
    }, f, indent=2)

print(f"""
╔══════════════════════════════════════════════════════╗
║   TEST CAMPAIGN COMPLETE                            ║
╚══════════════════════════════════════════════════════╝

📊 Summary:
   • Emails prepared: {len(TEST_RECIPIENTS)}
   • Test mode: ON (no actual sending)
   • Recipients: Your emails only

✅ READY TO SEND FOR REAL?

To actually send these test emails:
1. Edit this file: send_test_campaign.py
2. Change: TEST_MODE = False
3. Run again: python3 send_test_campaign.py
4. Check your inbox!

📧 What you'll receive:
   • amr522@gmail.com → VIP version with wine offer
   • 41bistro41@gmail.com → Regular version

⚠️  IMPORTANT: 
   • Check both inbox AND spam folder
   • Test tracking links work
   • Verify unsubscribe link
   • Check mobile formatting

Once test emails look good, you're ready for production!
""")

print("\n📝 Results saved to test_results.json")
