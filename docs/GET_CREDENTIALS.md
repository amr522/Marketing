# 🔑 41 BISTRO - WHERE TO FIND EACH CREDENTIAL

## Quick Links - Open These in Chrome:

### 1. TOAST POS
**Direct Link**: https://www.toasttab.com/restaurants/admin/integrations/api-settings
```
TOAST_API_TOKEN = [Copy the API Token shown on page]
TOAST_RESTAURANT_GUID = [Copy the Restaurant GUID]
TOAST_LOCATION_ID = [Copy the Location ID]
```

### 2. OpenTable
**Direct Link**: https://restaurant.opentable.com/v2/marketing/tools
```
OPENTABLE_API_KEY = [Click "API Access" → Copy API Key]
OPENTABLE_RESTAURANT_ID = 41-bistro-fort-myers [Already set]
```

### 3. Google Business Profile
**Direct Link**: https://business.google.com/locations
```
GOOGLE_BUSINESS_ACCOUNT_ID = [Number in URL after /accounts/]
GOOGLE_BUSINESS_LOCATION_ID = [Click "41 Bistro" → number in URL after /locations/]
```
Example URL: business.google.com/locations/123456789 ← This number

### 4. RESY
**Direct Link**: https://resy.com/manager/venues
```
RESY_VENUE_ID = [Click on "41 Bistro" → ID shown in URL or page]
```

### 5. Apple Maps Connect
**Direct Link**: https://mapsconnect.apple.com
```
APPLE_PLACE_ID = [Click "Manage My Business" → Find 41 Bistro → Copy Place ID]
```

### 6. Instagram/Facebook
**Direct Link**: https://business.facebook.com/latest/inbox/instagram_direct
```
FACEBOOK_PAGE_ID = [Settings → Pages → 41 Bistro → Page ID]
INSTAGRAM_ACCOUNT_ID = [Settings → Instagram accounts → Account ID]
```

---

## 📋 COPY-PASTE TEMPLATE

Once you collect the values above, paste them here and I'll update your .env:

```bash
# Copy this format and fill in the values:

TOAST_API_TOKEN=paste_token_here
TOAST_RESTAURANT_GUID=paste_guid_here
TOAST_LOCATION_ID=paste_location_id_here

OPENTABLE_API_KEY=paste_key_here

GOOGLE_BUSINESS_ACCOUNT_ID=paste_account_id_here
GOOGLE_BUSINESS_LOCATION_ID=paste_location_id_here

RESY_VENUE_ID=paste_venue_id_here

APPLE_PLACE_ID=paste_place_id_here

FACEBOOK_PAGE_ID=paste_page_id_here
INSTAGRAM_ACCOUNT_ID=paste_account_id_here
```

---

## 🚀 QUICK EXTRACTION STEPS

### Step 1: TOAST (Most Important)
1. Open: https://www.toasttab.com/restaurants/admin/integrations/api-settings
2. You'll see:
   - API Token: `eyJ0eXAiOi...` (long string)
   - Restaurant GUID: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
   - Location ID: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
3. Copy all three

### Step 2: Google Business
1. Open: https://business.google.com/locations
2. Look at the URL - you'll see: `/accounts/1234567890/locations`
3. That number (1234567890) is your ACCOUNT_ID
4. Click on "41 Bistro"
5. New URL will have: `/locations/9876543210`
6. That number (9876543210) is your LOCATION_ID

### Step 3: RESY
1. Open: https://resy.com/manager/venues
2. Click on "41 Bistro"
3. Look at URL or page for venue ID (usually 4-5 digits like: 1234)

### Step 4: OpenTable
1. Open: https://restaurant.opentable.com/v2/marketing/tools
2. Look for "API Access" section
3. If no API key visible, click "Request API Access"
4. Copy the key when shown

---

## ✅ What You Already Have

These are already in your .env:
- ✅ BREVO_API_KEY (working)
- ✅ Business email: chef@41bistro.com
- ✅ Business hours: 11 AM - 10 PM
- ✅ Restaurant info

---

## 📝 Priority Order

Get these first (most important):
1. **TOAST** - Critical for customer data
2. **Google Business** - For local SEO
3. **RESY** - For booking links
4. **OpenTable** - For reservations

These can wait:
5. Apple Maps - Nice to have
6. Instagram/Facebook - For social posting

---

## 💡 Tips

- All these pages should already be open in your Chrome
- If not logged in, use your existing credentials
- Some platforms hide API keys under "Settings" → "Integrations" or "Developer"
- TOAST is the most critical - without it, customer sync won't work

---

Once you have the credentials, either:
1. Edit the .env file directly, OR
2. Give me the values and I'll update it for you