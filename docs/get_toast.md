# 🔑 TOAST CREDENTIALS - QUICK EXTRACTION

## Login Info
- **Username**: amr522@gmail.com
- **Password**: 19050Fort$$

## Steps to Get Your TOAST API Credentials

### 1. Login to TOAST
Open in Chrome: https://www.toasttab.com/login

Use your credentials above to login.

### 2. Navigate to API Settings
After login, go directly to:
https://www.toasttab.com/restaurants/admin/integrations/api-settings

**OR** navigate manually:
- Click on "Admin" or "Settings"
- Look for "Integrations" or "API"
- Click on "API Settings" or "API Access"

### 3. Find Your Credentials

You should see THREE pieces of information on this page:

#### A. API Token
- Look for: **API Token** or **Access Token**
- It will start with: `eyJ`
- It's a long string like: `eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...`
- **Copy the entire token**

#### B. Restaurant GUID
- Look for: **Restaurant GUID** or **Restaurant ID**
- Format: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
- Example: `a1b2c3d4-e5f6-7890-abcd-ef1234567890`
- **Copy this GUID**

#### C. Location ID
- Look for: **Location ID** or **Location GUID**
- Format: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
- Example: `98765432-abcd-ef12-3456-789012345678`
- **Copy this ID**

### 4. Paste Your Credentials Here

Once you have all three, paste them below:

```bash
# PASTE YOUR TOAST CREDENTIALS HERE:

TOAST_API_TOKEN=
TOAST_RESTAURANT_GUID=
TOAST_LOCATION_ID=
```

### 5. Update Your .env File

I'll update the .env file for you once you provide these values.

---

## 🆘 Can't Find Them?

### Alternative Locations:
1. Try: **Settings → Integrations → API**
2. Try: **Developer → API Access**
3. Try: **Admin → API Settings**

### Still Can't Find?
The API settings might be under:
- Restaurant Management
- Developer Portal
- Integration Settings
- Third-party Access

### Need API Access?
If you see "Request API Access" button:
1. Click it
2. Fill out the form
3. Wait for approval (usually instant)
4. Refresh the page

---

## 📝 What They Look Like

**API Token Example:**
```
eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJ0b2FzdCIsImF1ZCI6InRvYXN0IiwiaWF0IjoxNzA0MDY3MjAwLCJleHAiOjE3MzU2ODk2MDB9.1234567890abcdefghijklmnopqrstuvwxyz
```

**Restaurant GUID Example:**
```
a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

**Location ID Example:**
```
98765432-abcd-ef12-3456-789012345678
```

---

## ✅ Once You Have Them

Paste all three values and I'll:
1. Update your .env file
2. Test the connection
3. Start the autonomous system

You're just 3 copy-pastes away from full automation!