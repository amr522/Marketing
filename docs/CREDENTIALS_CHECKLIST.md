# 🔐 41 BISTRO CREDENTIALS & ACCESS CHECKLIST
## Everything needed to start autonomous development

### ✅ REQUIRED CREDENTIALS (Must Have)

#### 1. TOAST POS API
```bash
TOAST_API_TOKEN=          # Get from TOAST dashboard
TOAST_RESTAURANT_GUID=     # Your restaurant ID
TOAST_LOCATION_ID=         # Location identifier
TOAST_MANAGEMENT_GROUP=    # Management group ID
```
**How to get:**
1. Log into TOAST Back Office: https://www.toasttab.com/login
2. Go to: Account Settings → API Settings
3. Generate API token with scopes:
   - `orders.read`
   - `customers.read`
   - `loyalty.read`
   - `inventory.read`
   - `configuration.read`

#### 2. OpenTable API
```bash
OPENTABLE_API_KEY=         # API key
OPENTABLE_RESTAURANT_ID=   # Restaurant ID (usually "41-bistro-fort-myers")
OPENTABLE_CLIENT_SECRET=   # Client secret
```
**How to get:**
1. Log into OpenTable for Restaurants: https://restaurant.opentable.com/
2. Go to: Marketing → API Access
3. Request API credentials (may take 24-48 hours)
4. Restaurant ID is in your OpenTable URL

#### 3. RESY Integration
```bash
RESY_VENUE_ID=            # Your venue ID
RESY_API_TOKEN=           # API token (if using API)
RESY_PARTNER_ID=          # Partner ID
```
**How to get:**
1. Log into RESY Manager: https://resy.com/manager
2. Go to: Settings → Integrations
3. Note: For basic booking links, you only need venue ID
4. API access requires contacting RESY support

#### 4. Claude (Anthropic) API
```bash
ANTHROPIC_API_KEY=        # Your Claude API key
```
**How to get:**
1. Go to: https://console.anthropic.com/
2. Create account or login
3. Go to: API Keys → Create Key
4. Select highest plan for all models access

#### 5. Google Business Profile API
```bash
GOOGLE_BUSINESS_ACCOUNT_ID=   # Account ID
GOOGLE_BUSINESS_LOCATION_ID=  # Location ID
GOOGLE_MAPS_API_KEY=          # Maps API key
```
**How to get:**
1. Go to: https://console.cloud.google.com/
2. Create project or select existing
3. Enable APIs:
   - Google My Business API
   - Google Maps API
4. Create service account and download JSON key
5. Get Account/Location IDs from: https://business.google.com/

#### 6. Email Platform (Brevo/SendinBlue)
```bash
BREVO_API_KEY=            # API key
BREVO_SENDER_EMAIL=       # Verified sender email
BREVO_SENDER_NAME=        # "41 Bistro"
```
**How to get:**
1. Sign up at: https://www.brevo.com/ (FREE tier)
2. Verify your domain: 41bistro.com
3. Go to: SMTP & API → API Keys
4. Generate v3 API key

---

### 📋 OPTIONAL BUT HELPFUL

#### 7. Weather API (for Florida weather triggers)
```bash
WEATHER_API_KEY=          # OpenWeatherMap or Weather.com
LOCATION_LAT=26.4352      # Fort Myers latitude
LOCATION_LON=-81.8071     # Fort Myers longitude
```
**How to get:**
1. Sign up at: https://openweathermap.org/api (FREE tier)
2. Or use: https://www.weatherapi.com/ (FREE tier)

#### 8. Social Media (for monitoring)
```bash
FACEBOOK_PAGE_TOKEN=      # For posting/monitoring
INSTAGRAM_ACCESS_TOKEN=   # If using Instagram API
GOOGLE_ALERTS_EMAIL=      # For competitor monitoring
```

#### 9. Apple Maps Connect
```bash
APPLE_TEAM_ID=           # Apple Developer Team ID
APPLE_MAPS_ID=           # Maps Connect ID
```
**How to get:**
1. Go to: https://mapsconnect.apple.com/
2. Claim your business
3. No API needed for basic management

#### 10. Yelp Business
```bash
YELP_BUSINESS_ID=        # Your Yelp business ID
```
**How to get:**
1. Claim at: https://biz.yelp.com/
2. Note: API not needed, just login for management

---

### 🏢 BUSINESS INFORMATION (Hardcode These)

```python
RESTAURANT_INFO = {
    "name": "41 Bistro",
    "address": "19050 S Tamiami Trail, Fort Myers, FL 33908",
    "phone": "(239) 672-7173",
    "website": "https://41bistro.com",
    "email": "chef@41bistro.com",
    "capacity": 215,
    "private_capacity": 100,
    "hours": {
        "daily": "11:00 AM - 10:00 PM"
    },
    "chef": "Omar Ismail",
    "features": ["Robot Server", "Live Music Friday", "Outdoor Patio"],
    "ratings": {
        "opentable": 4.8,
        "tripadvisor": 5.0,
        "google": 4.7
    }
}
```

---

### 🔧 LOCAL SYSTEM SETUP (No Credentials Needed)

```bash
# PostgreSQL (Local)
DATABASE_HOST=localhost
DATABASE_NAME=bistro_marketing
DATABASE_USER=postgres
DATABASE_PASSWORD=        # Usually empty for local

# QWEN (Local AI)
OLLAMA_HOST=localhost:11434
QWEN_MODEL=qwen

# File Storage
ASSETS_PATH=/Users/amroheidak/Marketing/assets
BACKUPS_PATH=/Users/amroheidak/Marketing/backups
LOGS_PATH=/Users/amroheidak/Marketing/logs
```

---

### 📝 CREATE YOUR .env FILE

```bash
# Create .env file with all credentials
cat > .env << 'EOF'
# REQUIRED - Core Systems
TOAST_API_TOKEN=your_token_here
TOAST_RESTAURANT_GUID=your_guid_here
OPENTABLE_API_KEY=your_key_here
OPENTABLE_RESTAURANT_ID=41-bistro-fort-myers
RESY_VENUE_ID=your_venue_id
ANTHROPIC_API_KEY=your_claude_key
GOOGLE_BUSINESS_ACCOUNT_ID=your_account_id
BREVO_API_KEY=your_brevo_key
BREVO_SENDER_EMAIL=chef@41bistro.com

# OPTIONAL - Nice to Have
WEATHER_API_KEY=your_weather_key
FACEBOOK_PAGE_TOKEN=optional
YELP_BUSINESS_ID=optional

# LOCAL - No changes needed
DATABASE_HOST=localhost
DATABASE_NAME=bistro_marketing
OLLAMA_HOST=localhost:11434
EOF
```

---

### 🚀 QUICK START COMMANDS

Once you have credentials:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up local database
brew install postgresql@14
brew services start postgresql@14
createdb bistro_marketing

# 3. Install QWEN for local AI
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull qwen

# 4. Test TOAST connection
python3 -c "
from dotenv import load_dotenv
import os
import requests
load_dotenv()
token = os.getenv('TOAST_API_TOKEN')
response = requests.get(
    'https://api.toasttab.com/config/v2/restaurants',
    headers={'Authorization': f'Bearer {token}'}
)
print('✅ TOAST Connected' if response.status_code == 200 else '❌ TOAST Failed')
"

# 5. Start autonomous system
./claude_session.sh
python3 autonomous_dev.py
```

---

### 🔒 SECURITY NOTES

1. **NEVER commit .env file**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **Use environment variables in production**
   ```bash
   export TOAST_API_TOKEN=your_token
   ```

3. **Rotate API keys quarterly**
   - Set calendar reminder
   - Update in .env
   - Test all connections

4. **Backup credentials securely**
   - Use password manager
   - Keep offline copy
   - Document which person has access

---

### ✅ CREDENTIALS PRIORITY

**Must have TODAY:**
1. TOAST API (critical - all data comes from here)
2. ANTHROPIC_API_KEY (for Claude AI)
3. BREVO_API_KEY (for emails)

**Can add LATER:**
4. OpenTable API (can manual export initially)
5. Google Business API (can manual post initially)
6. Weather API (can add when ready)

**Nice to have:**
7. RESY API (booking links work without API)
8. Social media tokens (can monitor manually)

---

### 📞 SUPPORT CONTACTS

- **TOAST Support**: 1-617-297-1005
- **OpenTable Support**: 1-415-344-4200
- **RESY Support**: support@resy.com
- **Anthropic Support**: support@anthropic.com
- **Brevo Support**: contact@brevo.com

---

### 🎯 NEXT STEPS

1. ✅ Gather TOAST credentials (most important)
2. ✅ Get Anthropic API key
3. ✅ Sign up for Brevo (free)
4. ✅ Create .env file
5. ✅ Run test commands above
6. ✅ Start autonomous system

---

**Remember**: The system works with just TOAST + Claude + Brevo. Everything else enhances but isn't blocking.

Last Updated: 2024-12-24