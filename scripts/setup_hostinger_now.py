#!/usr/bin/env python3
"""
HOSTINGER EMAIL SETUP WIZARD
Step-by-step guide to get your email working
"""

import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

print("""
╔══════════════════════════════════════════════════════╗
║   HOSTINGER EMAIL SETUP WIZARD                      ║
║   Let's get your email working in 5 minutes         ║
╚══════════════════════════════════════════════════════╝
""")

print("""
📝 STEP 1: GET YOUR HOSTINGER EMAIL PASSWORD
─────────────────────────────────────────────

1. Open your browser and go to:
   👉 https://hpanel.hostinger.com

2. Login with your Hostinger account

3. Look for one of these options:
   • "Email Accounts" 
   • "Emails"
   • "Professional Email"
   • "Titan Email" (if using Titan)

4. Find: chef@41bistro.com
   (or create it if it doesn't exist)

5. Click "Manage" or "Settings"

6. Reset/View password

⏸️  PAUSE HERE - Get your password first, then continue...
""")

input("\n✅ Press ENTER when you have your email password...")

print("""
📝 STEP 2: SAVE YOUR PASSWORD
─────────────────────────────────────────────
""")

password = input("Enter your chef@41bistro.com password: ")

if password:
    # Save to .env file
    with open('.env', 'a') as f:
        f.write(f"\nHOSTINGER_EMAIL_PASSWORD={password}\n")
    print("✅ Password saved to .env file")
else:
    print("⚠️  No password entered")
    exit()

print("""
📝 STEP 3: TEST YOUR EMAIL CONNECTION
─────────────────────────────────────────────
""")

def test_hostinger_connection(password):
    """Test if we can connect to Hostinger SMTP"""
    
    # Try different possible Hostinger SMTP servers
    servers_to_try = [
        {'host': 'smtp.hostinger.com', 'port': 587},
        {'host': 'smtp.titan.email', 'port': 587},
        {'host': 'mail.41bistro.com', 'port': 587},
        {'host': 'smtp.hostinger.com', 'port': 465}  # SSL
    ]
    
    email = 'chef@41bistro.com'
    
    for server_config in servers_to_try:
        print(f"\nTrying {server_config['host']}:{server_config['port']}...")
        
        try:
            context = ssl.create_default_context()
            
            if server_config['port'] == 465:
                # SSL connection
                server = smtplib.SMTP_SSL(server_config['host'], server_config['port'], context=context)
            else:
                # STARTTLS connection
                server = smtplib.SMTP(server_config['host'], server_config['port'])
                server.starttls(context=context)
            
            server.login(email, password)
            print(f"✅ SUCCESS! Connected to {server_config['host']}")
            
            # Save working configuration
            with open('working_smtp_config.txt', 'w') as f:
                f.write(f"SMTP_HOST={server_config['host']}\n")
                f.write(f"SMTP_PORT={server_config['port']}\n")
                f.write(f"SMTP_USER={email}\n")
                f.write(f"SMTP_PASS=*****\n")
            
            server.quit()
            return server_config
            
        except smtplib.SMTPAuthenticationError:
            print(f"❌ Wrong password for {server_config['host']}")
        except smtplib.SMTPConnectError:
            print(f"❌ Cannot connect to {server_config['host']}")
        except Exception as e:
            print(f"❌ Error: {str(e)[:50]}")
    
    return None

# Test connection
working_config = test_hostinger_connection(password)

if not working_config:
    print("""
⚠️  COULDN'T CONNECT - TROUBLESHOOTING:

1. CHECK EMAIL EXISTS:
   • Go back to Hostinger panel
   • Make sure chef@41bistro.com exists
   • Try creating it if it doesn't

2. CHECK PASSWORD:
   • Reset the password in Hostinger
   • Use the new password
   • Make sure no special characters causing issues

3. CHECK EMAIL SERVICE:
   • You might be using Titan Email (not Hostinger)
   • Check your emails section in Hostinger
   • Look for "Titan" branding

4. ALTERNATIVE EMAIL:
   • Try using amr522@gmail.com for now
   • Or create a new email like marketing@41bistro.com
    """)
else:
    print(f"""
╔══════════════════════════════════════════════════════╗
║   🎉 SUCCESS! EMAIL CONNECTED!                      ║
╚══════════════════════════════════════════════════════╝

✅ WORKING CONFIGURATION:
   • Server: {working_config['host']}
   • Port: {working_config['port']}
   • Email: chef@41bistro.com
   • Status: CONNECTED

📧 NOW LET'S SEND A TEST EMAIL
─────────────────────────────────────────────
    """)
    
    # Send test email
    def send_test_email(config, password):
        """Send a test email to verify everything works"""
        
        sender_email = "chef@41bistro.com"
        receiver_email = "amr522@gmail.com"
        
        message = MIMEMultipart("alternative")
        message["Subject"] = "Test from 41 Bistro Marketing System"
        message["From"] = f"41 Bistro <{sender_email}>"
        message["To"] = receiver_email
        
        html = f"""
        <html>
        <body style="font-family: Arial; padding: 20px;">
            <h2 style="color: #8B0000;">✅ Email System Working!</h2>
            <p>Great news! Your Hostinger email is now connected.</p>
            <p><strong>Configuration:</strong></p>
            <ul>
                <li>Server: {config['host']}</li>
                <li>Port: {config['port']}</li>
                <li>Sender: chef@41bistro.com</li>
                <li>Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
            </ul>
            <p>You're ready to send marketing emails to all 3,164 customers!</p>
            <hr>
            <p style="color: #666; font-size: 12px;">
                This is a test from your 41 Bistro marketing automation system.
            </p>
        </body>
        </html>
        """
        
        part = MIMEText(html, "html")
        message.attach(part)
        
        try:
            context = ssl.create_default_context()
            
            if config['port'] == 465:
                server = smtplib.SMTP_SSL(config['host'], config['port'], context=context)
            else:
                server = smtplib.SMTP(config['host'], config['port'])
                server.starttls(context=context)
            
            server.login(sender_email, password)
            text = message.as_string()
            server.sendmail(sender_email, receiver_email, text)
            server.quit()
            
            print(f"✅ Test email sent to {receiver_email}")
            print("   Check your inbox!")
            return True
            
        except Exception as e:
            print(f"❌ Could not send test: {e}")
            return False
    
    if send_test_email(working_config, password):
        print(f"""
╔══════════════════════════════════════════════════════╗
║   🎉 EVERYTHING WORKING PERFECTLY!                  ║
╚══════════════════════════════════════════════════════╝

✅ WHAT'S READY:
   • Hostinger email connected
   • chef@41bistro.com verified
   • Test email sent successfully
   • 3,164 customers ready to receive

🚀 NEXT STEPS:

1. CHECK YOUR INBOX (amr522@gmail.com)
   • Verify test email arrived
   • Check it's not in spam

2. SEND FIRST CAMPAIGN
   Run: python3 hostinger_campaigns.py
   
3. START WITH SMALL BATCH
   • Send to 50 lunch customers first
   • Monitor deliverability
   • Then scale to all 3,164

💪 YOU NOW HAVE:
   • Full email control (your server)
   • No third-party restrictions
   • No daily limits
   • $0 extra cost
   • Professional sender domain

Ready to launch your first campaign!
        """)

print("\n✅ Setup wizard complete!")