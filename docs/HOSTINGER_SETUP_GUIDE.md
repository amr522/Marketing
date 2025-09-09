# 🚀 HOSTINGER EMAIL SETUP - QUICK GUIDE

## 📋 STEP-BY-STEP INSTRUCTIONS

### Step 1: Get Your Email Password

1. **Open Hostinger Panel**
   - Go to: https://hpanel.hostinger.com
   - Login with your Hostinger account

2. **Find Email Section**
   Look for one of these:
   - "Email Accounts"
   - "Professional Email" 
   - "Titan Email"
   - "Email" in the sidebar

3. **Locate chef@41bistro.com**
   - If it exists → Click "Manage" → Reset password
   - If it doesn't exist → Create it now:
     - Click "Create Email Account"
     - Email: `chef@41bistro.com`
     - Password: Create a strong one
     - Save the password!

### Step 2: Save Your Password

Create a file called `.env` in the Marketing folder with:
```
HOSTINGER_EMAIL_PASSWORD=your-password-here
```

Or run this command (replace `your-password` with actual password):
```bash
echo "HOSTINGER_EMAIL_PASSWORD=your-password" >> /Users/amroheidak/Marketing/.env
```

### Step 3: Test Connection

Run this test script:
```bash
python3 test_hostinger.py
```

---

## 🔧 HOSTINGER EMAIL SETTINGS

Depending on your Hostinger email service:

### Option A: Regular Hostinger Email
```
SMTP Server: smtp.hostinger.com
Port: 587 (STARTTLS) or 465 (SSL)
Username: chef@41bistro.com
Password: [your password]
```

### Option B: Titan Email (Premium)
```
SMTP Server: smtp.titan.email
Port: 587 (STARTTLS)
Username: chef@41bistro.com
Password: [your password]
```

### Option C: Custom Domain
```
SMTP Server: mail.41bistro.com
Port: 587
Username: chef@41bistro.com
Password: [your password]
```

---

## 📝 WHAT TO DO NOW

1. **Get into Hostinger** → https://hpanel.hostinger.com
2. **Find your email section**
3. **Get/reset password for chef@41bistro.com**
4. **Tell me the password** (I'll set it up)

OR

If you can't find chef@41bistro.com, tell me:
- What email service shows in Hostinger? (Regular/Titan/Other)
- What emails DO exist? (maybe admin@41bistro.com?)
- Should we create chef@41bistro.com?

---

## 🆘 TROUBLESHOOTING

### Can't find email section?
- Look for "Titan" logo (orange)
- Check "Domains" → 41bistro.com → "Email"
- Try "Billing" → See what email service you pay for

### No chef@41bistro.com?
- We can use any @41bistro.com email
- Or create a new one like:
  - marketing@41bistro.com
  - info@41bistro.com
  - admin@41bistro.com

### Forgot Hostinger login?
- Reset at: https://hpanel.hostinger.com/login
- Check your email for Hostinger invoices (has account info)

---

## ✅ Once You Have The Password

Just tell me the password and I'll:
1. Configure the email system
2. Send a test to verify
3. Ready to email all 3,164 customers!

**No Brevo issues, no limits, just your email server!**