#!/usr/bin/env python3
"""
QUICK TEST - Send 5 Test Emails
Safe way to test before going live
"""

import json
from datetime import datetime

print("""
╔══════════════════════════════════════════════════════╗
║   QUICK TEST - 5 EMAIL CAMPAIGN                     ║
║   Testing with safe internal emails                 ║
╚══════════════════════════════════════════════════════╝
""")

# Test recipients (use your own emails)
TEST_RECIPIENTS = [
    {'email': 'chef@41bistro.com', 'name': 'Chef', 'visits': 100},
    {'email': 'amr522@gmail.com', 'name': 'Amr', 'visits': 50},
    # Add 3 more test emails here
]

print("\n🧪 TEST MODE - Would send to:")
for recipient in TEST_RECIPIENTS:
    print(f"   • {recipient['email']} ({recipient['name']})")

print("""
📧 SAMPLE CAMPAIGN:
   Subject: Tuesday Lunch Special - Quick & Delicious
   
   Dear [Name],
   
   Join us for our business lunch special today!
   Express service guaranteed - perfect for your busy schedule.
   
   Today's Special: Truffle Pasta with Caesar Salad - $15
   Served 11:30 AM - 2:30 PM
   
   Reserve: 41bistro.com or call (239) 672-7173
   
   See you soon!
   The 41 Bistro Team

✅ When ready to test:
   1. Add your test emails above
   2. Run: python3 send_test_campaign.py
   3. Check inbox and spam folder
   4. Verify tracking works
   
⚠️  IMPORTANT: Test with YOUR emails first!
""")

# Save test configuration
test_config = {
    'test_date': datetime.now().isoformat(),
    'recipients': len(TEST_RECIPIENTS),
    'campaign_type': 'lunch_special',
    'mode': 'test',
    'ready_for_production': False
}

with open('test_config.json', 'w') as f:
    json.dump(test_config, f, indent=2)

print("\n📝 Next: Create send_test_campaign.py with Brevo integration")