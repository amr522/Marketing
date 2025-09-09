# 🎯 QUICK EXPORT GUIDE - Get ALL Your Customers!

## Current Status
✅ **TOAST**: 2,612 customers loaded  
⏳ **RESY**: 0 (need export)  
⏳ **OpenTable**: 0 (need export)  
⏳ **Google/Yelp/Apple**: 0 (need setup)

**Expected Total: 5,000-7,000 unique contacts**

---

## 1️⃣ RESY Export (5 minutes)
1. Open: https://tables.resy.com
2. Login with your restaurant account
3. Click **Guests** → **Export to CSV**
4. Save as: `/Users/amroheidak/Marketing/Data/resy_customers.csv`

## 2️⃣ OpenTable Export (5 minutes)
1. Open: https://restaurant.opentable.com
2. Login with restaurant account
3. Go to **Guest Center** → **Export Guests**
4. Choose: "All Time" + "Include all fields"
5. Save as: `/Users/amroheidak/Marketing/Data/opentable_customers.csv`

## 3️⃣ Google Business (2 minutes)
1. Open: https://business.google.com/dashboard
2. Select **41 Bistro**
3. Copy the URL (contains Place ID)
4. Paste here: `GOOGLE_PLACE_ID=https://www.google.com/search?q=41+Bistro&stick=H4sIAAAAAAAA_-NgU1I1qLCwSEkyNDG2NEwyTTMyTTW1MqhISkw2MbVISzW2SDYyTDQwXMTKaWKo4JRZXFKUDwBwgbS_NQAAAA&hl=en&mat=CVXCrnQorBREElcBYJahaQypX5cQc0tsoi4gAwGjagvRBPiGQdSU1COBf4Ev-8xpjuZBi6KU32I2igPXvKeFR_SQCqdrDkNSndYmMU2cX_6zCoFF2yybINbteOspKKSCfCA&authuser=0____________`

## 4️⃣ Yelp Business (3 minutes)
1. Open: https://biz.yelp.com
2. Login with business account
3. Go to **Activity** → **Customer Leads**
4. Export if available

## 5️⃣ Apple Maps (Optional)
1. Open: https://mapsconnect.apple.com
2. Check for customer insights

---

## 🚀 After Export
Once you have the CSV files, run:
```bash
python3 /Users/amroheidak/Marketing/extract_all_platforms.py
```

This will:
- Merge all databases
- Remove duplicates
- Create unified customer list
- Show total unique contacts

**No drift from plan - still $0/month, local only!**