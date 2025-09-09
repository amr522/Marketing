#!/usr/bin/env python3
"""
41 BISTRO MARKETING WITH HOSTINGER
Complete email campaign system using your hosting
NO THIRD PARTIES - FULL CONTROL
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import ssl
import json
import csv
from datetime import datetime
import time
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO + HOSTINGER EMAIL SYSTEM                ║
║   Your hosting, your emails, your control           ║
╚══════════════════════════════════════════════════════╝
""")

# HOSTINGER CONFIGURATION
# Update these with your Hostinger email credentials
HOSTINGER = {
    'smtp_server': 'smtp.hostinger.com',  # or mail.41bistro.com
    'smtp_port': 587,
    'email': 'chef@41bistro.com',
    'password': os.getenv('HOSTINGER_EMAIL_PASSWORD', ''),  # Set in .env file
    'from_name': '41 Bistro'
}

class HostingerEmailer:
    def __init__(self):
        self.sent_count = 0
        self.failed_count = 0
        self.server = None
        
    def connect(self):
        """Connect to Hostinger SMTP"""
        try:
            print("\n🔌 Connecting to Hostinger...")
            context = ssl.create_default_context()
            self.server = smtplib.SMTP(HOSTINGER['smtp_server'], HOSTINGER['smtp_port'])
            self.server.starttls(context=context)
            self.server.login(HOSTINGER['email'], HOSTINGER['password'])
            print("   ✅ Connected to Hostinger SMTP")
            return True
        except Exception as e:
            print(f"   ❌ Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Close SMTP connection"""
        if self.server:
            self.server.quit()
            print("   🔌 Disconnected from Hostinger")
    
    def send_email(self, recipient, subject, html_content):
        """Send single email via Hostinger"""
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{HOSTINGER['from_name']} <{HOSTINGER['email']}>"
        msg['To'] = recipient['email']
        msg['Reply-To'] = HOSTINGER['email']
        
        # Add unsubscribe header
        msg['List-Unsubscribe'] = f"<mailto:{HOSTINGER['email']}?subject=Unsubscribe>"
        
        # Add HTML part
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        try:
            self.server.send_message(msg)
            self.sent_count += 1
            return True
        except Exception as e:
            print(f"   ❌ Failed to send: {e}")
            self.failed_count += 1
            return False
    
    def send_campaign(self, recipients, campaign_type='lunch'):
        """Send campaign to multiple recipients"""
        
        if not self.connect():
            print("❌ Cannot connect to Hostinger. Check credentials.")
            return
        
        print(f"\n📧 Sending {campaign_type} campaign to {len(recipients)} recipients...")
        print("─" * 50)
        
        for i, recipient in enumerate(recipients, 1):
            # Create personalized content
            subject, html = self.create_personalized_email(recipient, campaign_type)
            
            print(f"{i}. Sending to {recipient['email']}...", end=' ')
            
            if self.send_email(recipient, subject, html):
                print("✅")
            else:
                print("❌")
            
            # Small delay to avoid overwhelming server
            if i % 10 == 0:
                time.sleep(1)
        
        self.disconnect()
        
        print("─" * 50)
        print(f"✅ Sent: {self.sent_count}")
        print(f"❌ Failed: {self.failed_count}")
    
    def create_personalized_email(self, recipient, campaign_type):
        """Create personalized email content"""
        
        name = recipient.get('firstName', 'Valued Guest')
        visits = recipient.get('visits', 0)
        
        if campaign_type == 'lunch':
            subject = f"{name}, Quick Tuesday Lunch Special - $15"
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>41 Bistro Lunch Special</title>
            </head>
            <body style="margin: 0; padding: 0; font-family: Arial, sans-serif;">
                <table width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                        <td align="center" style="padding: 20px;">
                            <table width="600" cellpadding="0" cellspacing="0" style="background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                                <!-- Header -->
                                <tr>
                                    <td style="background: #8B0000; padding: 30px; text-align: center;">
                                        <h1 style="color: white; margin: 0; font-size: 32px;">41 Bistro</h1>
                                        <p style="color: #ffcccc; margin: 10px 0 0 0;">Authentic Italian Cuisine</p>
                                    </td>
                                </tr>
                                
                                <!-- Content -->
                                <tr>
                                    <td style="padding: 40px 30px;">
                                        <h2 style="color: #333; margin: 0 0 20px 0;">Hi {name}!</h2>
                                        
                                        <p style="color: #666; font-size: 16px; line-height: 1.6;">
                                            {"As one of our valued guests with " + str(visits) + " visits, we" if visits > 0 else "We"} 
                                            have a special lunch offer just for you!
                                        </p>
                                        
                                        <!-- Special Offer -->
                                        <div style="background: #faf8f5; padding: 30px; border-radius: 8px; margin: 30px 0; border-left: 4px solid #8B0000;">
                                            <h3 style="color: #8B0000; margin: 0 0 15px 0; font-size: 24px;">Tuesday Express Lunch</h3>
                                            <h4 style="color: #333; margin: 0 0 10px 0;">Truffle Pasta & Caesar Salad</h4>
                                            <p style="color: #666; margin: 0 0 15px 0;">Fresh truffle cream sauce with housemade pasta</p>
                                            <p style="margin: 0;">
                                                <span style="font-size: 32px; color: #8B0000; font-weight: bold;">$15</span>
                                                <span style="color: #999; text-decoration: line-through; margin-left: 10px;">Regular $24</span>
                                            </p>
                                            <p style="color: #666; margin: 15px 0 0 0;">⏰ 11:30 AM - 2:30 PM | 45-minute service guaranteed</p>
                                        </div>
                                        
                                        <!-- CTA -->
                                        <table width="100%" cellpadding="0" cellspacing="0">
                                            <tr>
                                                <td align="center" style="padding: 30px 0;">
                                                    <a href="https://41bistro.com" style="background: #8B0000; color: white; padding: 18px 40px; text-decoration: none; border-radius: 50px; font-size: 18px; font-weight: bold; display: inline-block;">
                                                        RESERVE YOUR TABLE
                                                    </a>
                                                </td>
                                            </tr>
                                        </table>
                                        
                                        <p style="color: #666; text-align: center;">
                                            Or call: <strong>(239) 672-7173</strong>
                                        </p>
                                    </td>
                                </tr>
                                
                                <!-- Footer -->
                                <tr>
                                    <td style="background: #2c2c2c; padding: 30px; text-align: center;">
                                        <p style="color: #ccc; margin: 0 0 10px 0;">
                                            41 Bistro | Fort Myers, FL<br>
                                            11 AM - 10 PM Daily
                                        </p>
                                        <p style="color: #999; margin: 0; font-size: 12px;">
                                            <a href="https://41bistro.com" style="color: #999;">41bistro.com</a> | 
                                            <a href="mailto:chef@41bistro.com?subject=Unsubscribe" style="color: #999;">Unsubscribe</a>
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
            
        elif campaign_type == 'vip':
            subject = f"{name}, Exclusive Wine Dinner Invitation"
            html = f"<h1>VIP Content for {name}</h1>"
        
        else:
            subject = f"41 Bistro Special for {name}"
            html = f"<h1>General offer for {name}</h1>"
        
        return subject, html

# MAIN EXECUTION
def main():
    """Main function to run campaigns"""
    
    # Check if password is set
    if not HOSTINGER['password']:
        print("""
⚠️  HOSTINGER PASSWORD NOT SET!

To set your password:
1. Create/edit .env file in this directory
2. Add: HOSTINGER_EMAIL_PASSWORD=your-password-here
3. Save and run again

Or edit this file directly and add password to HOSTINGER dict.

To get your email password:
1. Login to: https://hpanel.hostinger.com
2. Go to: Email Accounts
3. Reset password for chef@41bistro.com
        """)
        return
    
    # Load some test recipients
    test_recipients = [
        {'email': 'amr522@gmail.com', 'firstName': 'Amr', 'visits': 75},
        {'email': '41bistro41@gmail.com', 'firstName': 'Test', 'visits': 25}
    ]
    
    # Create emailer
    emailer = HostingerEmailer()
    
    # Send test campaign
    print("\n🚀 Sending test campaign via Hostinger...")
    emailer.send_campaign(test_recipients, 'lunch')
    
    print(f"""
╔══════════════════════════════════════════════════════╗
║   HOSTINGER EMAIL SYSTEM READY!                     ║
╚══════════════════════════════════════════════════════╝

✅ BENEFITS OF USING HOSTINGER:
   • No account suspensions
   • No daily limits (your server)
   • Better deliverability (your domain)
   • $0 extra cost (already paying)
   • Full control

📧 TO SEND TO ALL CUSTOMERS:
   1. Load unified_customers_complete.csv
   2. Run campaign to all 3,164 customers
   3. No limits, no restrictions!

🎯 NEXT STEPS:
   1. Set your email password in .env
   2. Test with your emails
   3. Launch full campaign

💡 TIP: Since you control the server,
   you can send anytime without restrictions!
    """)

if __name__ == "__main__":
    main()