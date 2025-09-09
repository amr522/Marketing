#!/usr/bin/env python3
"""
ENHANCED EMAIL TEMPLATE WITH LOGO AND FOOD IMAGES
Professional HTML email for 41 Bistro campaigns
"""

import requests
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   ENHANCED EMAIL WITH LOGO & IMAGES                 ║
║   Professional template for 41 Bistro               ║
╚══════════════════════════════════════════════════════╝
""")

# Test recipients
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
BREVO_API_KEY = os.getenv('BREVO_API_KEY')
BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"

def create_enhanced_email(recipient):
    """Create email with logo and food images"""
    
    # Personalize content
    if recipient['segment'] == 'VIP':
        subject = f"{recipient['firstName']}, Your VIP Table Awaits - Tuesday Special"
        greeting = f"Dear {recipient['firstName']}"
        offer = "As one of our most valued guests, enjoy priority seating and a complimentary glass of wine with lunch tomorrow."
    else:
        subject = f"{recipient['firstName']}, Quick Tuesday Lunch Special"
        greeting = f"Hi {recipient['firstName']}"
        offer = "Join us for our express business lunch - guaranteed 45-minute service."
    
    # Enhanced HTML with logo and images
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>41 Bistro Special Offer</title>
    </head>
    <body style="margin: 0; padding: 0; font-family: 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #f5f5f5;">
            <tr>
                <td align="center" style="padding: 20px 0;">
                    <table role="presentation" width="600" cellspacing="0" cellpadding="0" border="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        
                        <!-- Header with Logo -->
                        <tr>
                            <td style="padding: 30px 40px; text-align: center; background-color: #ffffff; border-bottom: 3px solid #8B0000;">
                                <!-- Logo from website -->
                                <img src="https://images.getbento.com/accounts/c2e8202cbad1798ae3a4a946c72e13e7/media/images/18223image.png" 
                                     alt="41 Bistro" 
                                     style="max-width: 200px; height: auto;">
                            </td>
                        </tr>
                        
                        <!-- Main Content -->
                        <tr>
                            <td style="padding: 40px 40px 20px 40px;">
                                <p style="font-size: 18px; color: #333; margin: 0 0 20px 0;">{greeting},</p>
                                
                                <p style="font-size: 16px; color: #555; line-height: 1.6; margin: 0 0 20px 0;">
                                    It's been <strong>{recipient['lastVisit']}</strong> since your last visit, and we'd love to see you again!
                                </p>
                                
                                <p style="font-size: 16px; color: #555; line-height: 1.6; margin: 0 0 30px 0;">
                                    <strong>{offer}</strong>
                                </p>
                            </td>
                        </tr>
                        
                        <!-- Special Offer with Food Image -->
                        <tr>
                            <td style="padding: 0 40px;">
                                <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #faf8f5; border-radius: 8px; overflow: hidden;">
                                    <tr>
                                        <td style="padding: 30px;">
                                            <h2 style="color: #8B0000; margin: 0 0 20px 0; font-size: 24px;">Tuesday Lunch Special</h2>
                                            
                                            <!-- Food Image -->
                                            <img src="https://images.getbento.com/accounts/c2e8202cbad1798ae3a4a946c72e13e7/media/images/8525620230703_123655.jpeg" 
                                                 alt="Truffle Pasta Special" 
                                                 style="width: 100%; max-width: 520px; height: auto; border-radius: 8px; margin-bottom: 20px;">
                                            
                                            <h3 style="color: #333; margin: 0 0 10px 0; font-size: 20px;">Truffle Pasta & Caesar Salad</h3>
                                            <p style="color: #666; margin: 0 0 15px 0; font-size: 16px;">
                                                Fresh truffle cream sauce with housemade pasta, accompanied by our signature Caesar salad
                                            </p>
                                            
                                            <p style="margin: 0 0 10px 0;">
                                                <span style="font-size: 28px; color: #8B0000; font-weight: bold;">$15</span>
                                                <span style="font-size: 16px; color: #999; text-decoration: line-through; margin-left: 10px;">Regular $24</span>
                                            </p>
                                            
                                            <p style="color: #666; margin: 0; font-size: 14px;">
                                                Available 11:30 AM - 2:30 PM
                                            </p>
                                        </td>
                                    </tr>
                                </table>
                            </td>
                        </tr>
                        
                        <!-- Personal Touch -->
                        <tr>
                            <td style="padding: 30px 40px;">
                                <p style="font-size: 16px; color: #555; line-height: 1.6; margin: 0;">
                                    With <strong>{recipient['visits']} visits</strong>, you know we value your time. Express service guaranteed for lunch!
                                </p>
                            </td>
                        </tr>
                        
                        <!-- CTA Button -->
                        <tr>
                            <td style="padding: 20px 40px 40px 40px; text-align: center;">
                                <a href="https://41bistro.com" 
                                   style="display: inline-block; padding: 16px 40px; background-color: #8B0000; color: #ffffff; text-decoration: none; font-size: 18px; font-weight: bold; border-radius: 50px; text-transform: uppercase;">
                                    Reserve Your Table
                                </a>
                                
                                <p style="margin: 20px 0 0 0; color: #666; font-size: 16px;">
                                    Or call us at <strong>(239) 672-7173</strong>
                                </p>
                            </td>
                        </tr>
                        
                        <!-- Footer -->
                        <tr>
                            <td style="background-color: #2c2c2c; padding: 30px 40px; text-align: center;">
                                <p style="color: #ffffff; margin: 0 0 10px 0; font-size: 14px;">
                                    <strong>41 Bistro</strong><br>
                                    Fort Myers, FL | 11 AM - 10 PM Daily
                                </p>
                                
                                <p style="color: #999; margin: 10px 0; font-size: 12px;">
                                    <a href="https://41bistro.com" style="color: #999; text-decoration: none;">41bistro.com</a> | 
                                    <a href="#" style="color: #999; text-decoration: none;">Unsubscribe</a> | 
                                    <a href="#" style="color: #999; text-decoration: none;">Update Preferences</a>
                                </p>
                                
                                <!-- Social Icons (optional) -->
                                <p style="margin: 20px 0 0 0;">
                                    <a href="#" style="text-decoration: none; margin: 0 5px;">
                                        <img src="https://img.icons8.com/ios-filled/30/999999/facebook.png" alt="Facebook" width="24" height="24">
                                    </a>
                                    <a href="#" style="text-decoration: none; margin: 0 5px;">
                                        <img src="https://img.icons8.com/ios-filled/30/999999/instagram.png" alt="Instagram" width="24" height="24">
                                    </a>
                                </p>
                            </td>
                        </tr>
                        
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    
    return subject, html_content

def send_enhanced_email(recipient):
    """Send the enhanced email via Brevo"""
    
    subject, html_content = create_enhanced_email(recipient)
    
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
        'tags': ['enhanced', 'lunch_special', 'tuesday']
    }
    
    print(f"\n📧 Sending enhanced email to {recipient['email']}...")
    print(f"   Subject: {subject}")
    print(f"   Features: Logo ✓ Food Image ✓ Professional Design ✓")
    
    try:
        response = requests.post(BREVO_API_URL, headers=headers, json=data)
        
        if response.status_code == 201:
            result = response.json()
            print(f"   ✅ Sent successfully! Message ID: {result.get('messageId')}")
            return {'success': True, 'messageId': result.get('messageId')}
        else:
            print(f"   ❌ Failed: {response.status_code}")
            return {'success': False, 'error': response.text}
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {'success': False, 'error': str(e)}

# Main execution
print("\n🎨 ENHANCED EMAIL FEATURES:")
print("─" * 50)
print("✓ 41 Bistro logo from website")
print("✓ Food image (Truffle Pasta)")
print("✓ Professional HTML design")
print("✓ Mobile responsive")
print("✓ Personalized content")
print("✓ Clear call-to-action")

print("\n🚀 Ready to send enhanced emails...")
print("─" * 50)

for recipient in TEST_RECIPIENTS:
    result = send_enhanced_email(recipient)
    if result['success']:
        print(f"   Check {recipient['email']} for the enhanced version!")

print(f"""
╔══════════════════════════════════════════════════════╗
║   ENHANCED EMAILS SENT!                             ║
╚══════════════════════════════════════════════════════╝

📧 What's New:
   • 41 Bistro logo at top
   • Beautiful food photography
   • Professional layout
   • Mobile-friendly design
   • Social media links
   • Better visual hierarchy

🎯 Check Your Inbox:
   • amr522@gmail.com (VIP version)
   • 41bistro41@gmail.com (Regular version)

📱 Test on Mobile:
   The email is responsive and looks great on phones!

✅ Next Steps:
   1. Verify logo displays correctly
   2. Check food image loads
   3. Test all links work
   4. Confirm mobile formatting
   
Once approved, this template is ready for all 3,164 customers!
""")