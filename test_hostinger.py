#!/usr/bin/env python3
"""
TEST HOSTINGER EMAIL CONNECTION
Simple script to verify your email works
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   TESTING HOSTINGER EMAIL                           ║
╚══════════════════════════════════════════════════════╝
""")

# Get password from .env file
password = os.getenv('HOSTINGER_EMAIL_PASSWORD', '')

if not password:
    print("""
⚠️  NO PASSWORD FOUND!

Please do ONE of these:

OPTION 1: Add to .env file
─────────────────────────
Create/edit: /Users/amroheidak/Marketing/.env
Add line: HOSTINGER_EMAIL_PASSWORD=your-password-here

OPTION 2: Edit this file
────────────────────────
Edit line 35 below and add your password directly:
password = "your-password-here"

Then run this script again!
    """)
    # Uncomment and add your password here:
    # password = "your-password-here"
    
    if not password:
        exit()

# Email configuration
EMAIL = "chef@41bistro.com"
TEST_RECIPIENT = "amr522@gmail.com"

# Servers to try
SERVERS = [
    {"name": "Hostinger SMTP", "host": "smtp.hostinger.com", "port": 587},
    {"name": "Hostinger SSL", "host": "smtp.hostinger.com", "port": 465},
    {"name": "Titan Email", "host": "smtp.titan.email", "port": 587},
    {"name": "Domain Mail", "host": "mail.41bistro.com", "port": 587},
]

print(f"Testing with email: {EMAIL}")
print(f"Password: {'*' * len(password)}")
print("-" * 50)

working_server = None

for server in SERVERS:
    print(f"\nTrying {server['name']}...")
    print(f"  Host: {server['host']}")
    print(f"  Port: {server['port']}")
    
    try:
        context = ssl.create_default_context()
        
        if server['port'] == 465:
            # SSL
            smtp = smtplib.SMTP_SSL(server['host'], server['port'], context=context, timeout=10)
        else:
            # STARTTLS
            smtp = smtplib.SMTP(server['host'], server['port'], timeout=10)
            smtp.starttls(context=context)
        
        smtp.login(EMAIL, password)
        print(f"  ✅ SUCCESS! Connected to {server['name']}")
        
        # Send test email
        print(f"  📧 Sending test to {TEST_RECIPIENT}...")
        
        msg = MIMEMultipart()
        msg['From'] = f"41 Bistro <{EMAIL}>"
        msg['To'] = TEST_RECIPIENT
        msg['Subject'] = "✅ Hostinger Email Working!"
        
        body = f"""
        <html>
        <body>
            <h2>Success! Your email is working.</h2>
            <p><strong>Configuration that works:</strong></p>
            <ul>
                <li>Server: {server['host']}</li>
                <li>Port: {server['port']}</li>
                <li>Email: {EMAIL}</li>
                <li>Time: {datetime.now()}</li>
            </ul>
            <p>You can now send to all 3,164 customers!</p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        smtp.send_message(msg)
        smtp.quit()
        
        print(f"  ✅ Email sent to {TEST_RECIPIENT}")
        working_server = server
        break
        
    except smtplib.SMTPAuthenticationError:
        print(f"  ❌ Wrong password")
    except smtplib.SMTPServerDisconnected:
        print(f"  ❌ Server not responding")
    except TimeoutError:
        print(f"  ❌ Connection timeout")
    except Exception as e:
        print(f"  ❌ Error: {str(e)[:50]}")

if working_server:
    print(f"""
╔══════════════════════════════════════════════════════╗
║   ✅ SUCCESS! EMAIL SYSTEM WORKING!                 ║
╚══════════════════════════════════════════════════════╝

WORKING CONFIGURATION:
Server: {working_server['host']}
Port: {working_server['port']}
Email: {EMAIL}

Check {TEST_RECIPIENT} for the test email!

Now you can run:
python3 hostinger_campaigns.py

To send to all 3,164 customers with NO LIMITS!
    """)
    
    # Save working config
    with open('hostinger_working.txt', 'w') as f:
        f.write(f"SMTP_SERVER={working_server['host']}\n")
        f.write(f"SMTP_PORT={working_server['port']}\n")
        f.write(f"SMTP_EMAIL={EMAIL}\n")
        f.write("STATUS=WORKING\n")
    
else:
    print("""
╔══════════════════════════════════════════════════════╗
║   ❌ COULD NOT CONNECT                              ║
╚══════════════════════════════════════════════════════╝

TROUBLESHOOTING:

1. CHECK PASSWORD:
   - Login to Hostinger
   - Reset password for chef@41bistro.com
   - Try again with new password

2. CHECK EMAIL EXISTS:
   - Make sure chef@41bistro.com exists
   - Or try another @41bistro.com email

3. CHECK SERVICE TYPE:
   - You might have Titan Email (not regular Hostinger)
   - Check your Hostinger billing

4. ALTERNATIVE:
   - Create new email: marketing@41bistro.com
   - Or use Gmail with app password for now
    """)