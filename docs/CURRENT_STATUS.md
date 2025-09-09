# 🚀 41 BISTRO SETUP - CURRENT STATUS

## ✅ WHAT'S WORKING NOW

### 1. Email System (Brevo)
- **Status**: ✅ Connected and tested
- **API Key**: Configured
- **Sender**: chef@41bistro.com
- **Cost**: $0/month (free tier)

### 2. Database (PostgreSQL)
- **Status**: ✅ Running
- **Database**: bistro_marketing created
- **Service**: postgresql@14
- **Cost**: $0/month (local hosting)

### 3. Local AI (Ollama + QWEN)
- **Status**: ✅ Installed and running
- **Model**: qwen2:7b (4.4GB)
- **Service**: localhost:11434
- **Cost**: $0/month (local hosting)

### 4. Business Configuration
- **Email**: chef@41bistro.com
- **Hours**: 11:00 AM - 10:00 PM daily
- **Address**: 19050 S Tamiami Trail, Fort Myers, FL 33908
- **Phone**: (239) 672-7173

---

## ⚠️ WHAT'S NEEDED

### 1. Anthropic API Key (CRITICAL)
```bash
# Get from: https://console.anthropic.com/
# Add to .env:
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### 2. TOAST Credentials (CRITICAL)
You have 3 options to get these:

**Option A: Use the manual guide**
```bash
# Open the guide with step-by-step instructions:
open GET_CREDENTIALS.md
```

**Option B: Use the interactive helper**
```bash
python3 simple_extract.py
# Follow the prompts to paste credentials
```

**Option C: Direct copy-paste**
```bash
# Edit this file and paste your credentials:
open PASTE_CREDENTIALS_HERE.txt
```

Then visit: https://www.toasttab.com/restaurants/admin/integrations/api-settings

---

## 📊 BUDGET STATUS

| Service | Monthly Cost | Status |
|---------|-------------|--------|
| Brevo Email | $0 | ✅ Active |
| PostgreSQL | $0 | ✅ Active |
| Ollama/QWEN | $0 | ✅ Active |
| Anthropic API | ~$50 | ⚠️ Need key |
| **TOTAL** | **$50/month** | Under budget! |

**Budget Remaining**: $228/month of $278 limit

---

## 🎯 QUICK START COMMANDS

Once you have the Anthropic API key and TOAST credentials:

```bash
# 1. Test everything is working
./quick_test.sh

# 2. Start the autonomous development system
./claude_session.sh

# 3. Run autonomous development
python3 autonomous_dev.py
```

---

## 📁 KEY FILES

### Configuration
- `.env` - All API credentials
- `.claude` - Immutable constraints (prevents drift)
- `PROJECT_CHECKLIST.md` - Development checklist

### Automation
- `autonomous_dev.py` - Self-running development system
- `daily_sync.py` - Daily customer sync (runs at 2 AM)
- `claude_session.sh` - Session launcher with guardrails

### Credential Extraction
- `GET_CREDENTIALS.md` - Manual extraction guide with links
- `simple_extract.py` - Interactive extraction helper
- `PASTE_CREDENTIALS_HERE.txt` - Direct paste template

### Testing
- `quick_test.sh` - Verify all systems
- `SETUP_COMPLETE.md` - Full setup documentation

---

## ⏱️ TIME TO COMPLETE

1. **Get Anthropic API key**: 2 minutes
2. **Extract TOAST credentials**: 5 minutes
3. **Test everything**: 1 minute

**Total**: ~8 minutes to full automation

---

## 🔄 WHAT HAPPENS NEXT

Once credentials are added:

1. System validates all connections
2. Daily sync starts automatically at 2 AM
3. Segments customers by actual visit patterns
4. Sends weekly emails to lunch customers
5. Sends monthly emails to dinner customers
6. Never exceeds $278/month budget
7. Runs 24/7 without human intervention

---

## 💡 IMPORTANT NOTES

- **DO NOT** upgrade any services (budget constraint)
- **DO NOT** use cloud hosting (local only requirement)
- **DO NOT** send SMS/text messages (email only)
- All data stays local on your machine
- System self-monitors to prevent drift

---

## 🆘 TROUBLESHOOTING

### If PostgreSQL stops:
```bash
brew services restart postgresql@14
```

### If Ollama isn't responding:
```bash
ollama serve &
```

### If you need to reset:
```bash
# Clean restart
brew services restart postgresql@14
ollama serve &
./quick_test.sh
```

---

## ✅ YOU'RE 90% READY!

Just need:
1. Anthropic API key (manual)
2. TOAST credentials (manual or use guides)

Then the system runs autonomously forever!