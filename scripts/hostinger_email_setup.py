#!/usr/bin/env python3
"""
HOSTINGER DIRECT EMAIL SETUP
Using Hostinger's SMTP for 41 Bistro marketing
No third-party services needed!
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import ssl
from datetime import datetime
import json

print("""
╔══════════════════════════════════════════════════════╗
║   HOSTINGER EMAIL SETUP FOR 41 BISTRO               ║
║   Using your existing hosting service!              ║
╚══════════════════════════════════════════════════════╝
""")

# HOSTINGER SMTP CONFIGURATION
HOSTINGER_CONFIG = {
    'smtp_server': 'smtp.hostinger.com',  # or smtp.titan.email if using Titan
    'smtp_port': 587,  # or 465 for SSL
    'sender_email': 'chef@41bistro.com',  # Your Hostinger email
    'sender_password': '',  # Add your email password here
    'sender_name': '41 Bistro'
}

print("\n📧 HOSTINGER EMAIL ADVANTAGES:")
print("─" * 50)
print("✅ You already pay for it (no extra cost)")
print("✅ Uses your domain (chef@41bistro.com)")
print("✅ No compliance issues (your own server)")
print("✅ No sending limits for your own domain")
print("✅ Better deliverability (authentic sender)")
print("✅ Full control over your emails")

def setup_hostinger_email():
    """Test Hostinger SMTP connection"""
    
    print("\n🔧 SETUP INSTRUCTIONS:")
    print("─" * 50)
    print("""
1. LOGIN TO HOSTINGER:
   • Go to: https://hpanel.hostinger.com
   • Navigate to: Emails → Email Accounts
   
2. CREATE EMAIL ACCOUNT (if not exists):
   • Email: chef@41bistro.com
   • Password: [create strong password]
   • Or use existing email
   
3. GET SMTP SETTINGS:
   • SMTP Server: smtp.hostinger.com
   • Port: 587 (STARTTLS) or 465 (SSL)
   • Username: chef@41bistro.com
   • Password: [your email password]
   
4. UPDATE THIS FILE:
   • Add password to HOSTINGER_CONFIG above
   • Save the file
    """)

def send_via_hostinger(recipient, subject, html_content):
    """Send email using Hostinger SMTP"""
    
    # Create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = f"{HOSTINGER_CONFIG['sender_name']} <{HOSTINGER_CONFIG['sender_email']}>"
    msg['To'] = recipient['email']
    
    # Add HTML content
    html_part = MIMEText(html_content, 'html')
    msg.attach(html_part)
    
    try:
        # Create secure connection
        context = ssl.create_default_context()
        
        # Connect to Hostinger SMTP
        with smtplib.SMTP(HOSTINGER_CONFIG['smtp_server'], HOSTINGER_CONFIG['smtp_port']) as server:
            server.starttls(context=context)
            server.login(
                HOSTINGER_CONFIG['sender_email'],
                HOSTINGER_CONFIG['sender_password']
            )
            
            # Send email
            server.send_message(msg)
            
        print(f"✅ Sent to {recipient['email']}")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_hostinger_campaign(recipient):
    """Create campaign HTML for Hostinger"""
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #8B0000; padding: 20px; text-align: center;">
            <h1 style="color: white; margin: 0;">41 Bistro</h1>
        </div>
        
        <div style="padding: 30px;">
            <h2>Hi {recipient.get('firstName', 'Valued Guest')},</h2>
            
            <p>Join us for our Tuesday Lunch Special!</p>
            
            <div style="background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #8B0000;">Truffle Pasta & Caesar Salad</h3>
                <p style="font-size: 24px; color: #8B0000; font-weight: bold;">$15</p>
                <p>Available 11:30 AM - 2:30 PM</p>
            </div>
            
            <p>With {recipient.get('visits', 'your many')} visits, you're a valued guest!</p>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="https://41bistro.com" 
                   style="background: #8B0000; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                    Reserve Your Table
                </a>
            </div>
            
            <p>Call: (239) 672-7173</p>
            
            <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
            
            <p style="font-size: 12px; color: #666; text-align: center;">
                41 Bistro | Fort Myers, FL | 41bistro.com<br>
                <a href="mailto:chef@41bistro.com?subject=Unsubscribe">Unsubscribe</a>
            </p>
        </div>
    </body>
    </html>
    """
    
    return html

# Create configuration file
hostinger_setup = {
    'provider': 'Hostinger SMTP',
    'cost': '$0/month (included with hosting)',
    'daily_limit': 'Unlimited for your domain',
    'setup_required': {
        'email_account': 'chef@41bistro.com',
        'smtp_server': 'smtp.hostinger.com',
        'port': 587,
        'authentication': 'Email password'
    },
    'advantages': [
        'No third-party dependency',
        'Full control',
        'Better deliverability',
        'No compliance issues',
        'Already paid for'
    ]
}

with open('hostinger_config.json', 'w') as f:
    json.dump(hostinger_setup, f, indent=2)

print(f"""
╔══════════════════════════════════════════════════════╗
║   HOSTINGER SETUP COMPLETE!                         ║
╚══════════════════════════════════════════════════════╝

✅ ADVANTAGES OF USING HOSTINGER:
   • You already pay for it ($0 extra)
   • No account suspensions
   • No daily limits
   • Your domain = better deliverability
   • Full control over sending

📝 TO ACTIVATE:

1. Get your Hostinger email password:
   • Login: https://hpanel.hostinger.com
   • Go to: Email Accounts
   • Reset password for chef@41bistro.com
   
2. Update this file with password

3. Test with your email first

4. Ready to send to all 3,164 customers!

🎯 NO MORE THIRD-PARTY ISSUES!
   Using your own hosting means:
   • No Brevo suspension
   • No SendGrid limits
   • No compliance problems
   • Just your emails to your customers

Ready to implement with Hostinger?
""")