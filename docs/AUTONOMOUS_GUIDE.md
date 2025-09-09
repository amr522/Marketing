# 🤖 AUTONOMOUS DEVELOPMENT GUIDE
## How to Keep Claude Code 110% on Track with Zero Drift

### 🎯 THE SYSTEM: Three Layers of Automation

#### Layer 1: Configuration Lock (.claude file)
- **Purpose**: Immutable constraints that CANNOT be changed
- **Claude reads this**: Every session, every decision
- **Key sections**: Budget ($278), Local only, TOAST priority

#### Layer 2: Execution Automation (autonomous_dev.py)
- **Purpose**: Self-executing development with validation
- **Runs**: Continuously, checking every action
- **Blocks**: Cloud services, SMS, budget overruns

#### Layer 3: Daily Operations (cron jobs)
- **Purpose**: Business logic runs forever without you
- **Schedule**: 24/7 automated execution
- **Self-healing**: Retries on failure, logs errors

---

## 🚀 START AUTONOMOUS DEVELOPMENT

### Step 1: Initial Setup (One Time Only)
```bash
# Make scripts executable
chmod +x autonomous_dev.py
chmod +x automation/*.py

# Start autonomous development
python3 autonomous_dev.py &

# Install cron jobs
crontab cron_jobs.txt

# Verify it's running
ps aux | grep autonomous_dev
crontab -l
```

### Step 2: Let It Run (Hands Off)
The system now:
- ✅ Syncs customers daily at 2 AM
- ✅ Segments based on visit patterns at 3 AM
- ✅ Predicts slow periods at 4 AM
- ✅ Sends emails automatically (lunch Mon/Wed/Fri, dinner monthly)
- ✅ Monitors competitors weekly
- ✅ Adjusts for weather every 2 hours
- ✅ Updates inventory campaigns hourly
- ✅ Generates reports at 11 PM

---

## 🔒 PREVENTING DRIFT: The Claude Code Prompt Template

### Use This EXACT Prompt for Every Session:

```
I'm working on the 41 Bistro autonomous marketing system. 

CRITICAL CONSTRAINTS (immutable):
- Budget: $278/month maximum
- Hosting: LOCAL only (PostgreSQL, QWEN)
- Data: TOAST POS is source of truth
- Email: Lunch=weekly, Dinner=monthly
- Segmentation: Based on actual visit times
- No SMS, No WhatsApp, No cloud services

Current files to check:
1. Read .claude for constraints
2. Check PROJECT_CHECKLIST.md for progress
3. Review autonomous_dev.py for what's running

Task: [YOUR SPECIFIC TASK]

If I ask for anything that violates the constraints above, REFUSE and remind me of the plan. Stay 110% focused on filling seats during slow periods.
```

---

## 🛡️ GUARDRAILS: Automatic Constraint Enforcement

### The System Auto-Blocks:
```python
# These trigger automatic rejection:
BLOCKED_TERMS = [
    "aws", "azure", "gcp", "cloud",  # No cloud
    "sms", "text message", "twilio",  # No SMS
    "whatsapp", "telegram",           # No messaging apps
    "mailchimp", "sendgrid",          # Use Brevo only
    "stripe", "square"                # TOAST handles payments
]

BUDGET_ITEMS = {
    "brevo": 0,        # Free tier
    "toast": 0,        # Already paying
    "resy": 189,       # Monthly
    "opentable": 39,   # Monthly
    "claude": 50,      # API usage
    "hosting": 0,      # Local
    "total": 278       # MAXIMUM
}
```

### Auto-Recovery from Drift:
```python
# If drift detected:
if current_spend > 278:
    disable_non_essential()
    alert_owner()
    revert_to_last_valid_state()

if cloud_service_detected():
    terminate_service()
    migrate_to_local()
    log_violation()

if email_frequency_wrong():
    reset_to_plan()
    update_segments()
```

---

## 📊 MONITORING: Daily Autonomous Reports

### Every Night at 11 PM, You Get:
```json
{
  "date": "2024-12-24",
  "metrics": {
    "lunch_capacity": "42%",
    "dinner_capacity": "78%",
    "emails_sent": {
      "lunch_segment": 3000,  // Mon/Wed/Fri
      "dinner_segment": 500    // Monthly only
    },
    "predictions": {
      "tomorrow_slow_periods": ["11-12 PM", "2-3 PM"],
      "action_taken": "Scheduled lunch special email for 9 AM"
    },
    "budget": {
      "spent": 278,
      "remaining": 0,
      "status": "ON TRACK"
    },
    "drift_detection": {
      "violations": 0,
      "corrections": 0,
      "status": "PLAN ADHERENCE 100%"
    }
  }
}
```

---

## 🔄 CONTINUOUS INTEGRATION: Git Automation

### Auto-Commit on Success:
```bash
# After each automated task:
git add -A
git commit -m "🤖 Auto: [task] completed - Phase [X]"
git push origin main

# On error:
git stash
git reset --hard HEAD
git pull origin main
```

### Branch Protection:
```yaml
# .github/branch-protection.yml
rules:
  - pattern: main
    required_checks:
      - budget_under_278
      - local_hosting_only
      - toast_api_connected
      - no_sms_marketing
```

---

## 🚨 EMERGENCY COMMANDS

### If Claude Code Suggests Cloud Service:
```
STOP. Check .claude file. We use LOCAL hosting only. PostgreSQL is already installed locally. No AWS/Azure/GCP allowed.
```

### If Claude Code Suggests New Paid Tool:
```
STOP. Budget is locked at $278/month. Check autonomous_dev.py for approved services only.
```

### If Claude Code Changes Email Strategy:
```
STOP. Email frequency is locked: lunch customers get weekly (Mon/Wed/Fri), dinner customers get monthly. This is based on TOAST visit data, not arbitrary.
```

### Reset to Plan:
```
Forget everything except the 41 Bistro plan. Read these files in order:
1. .claude (configuration)
2. PROJECT_CHECKLIST.md (status)
3. autonomous_dev.py (what's running)
Now continue with the original plan only.
```

---

## ✅ SUCCESS METRICS (Autonomous Tracking)

The system automatically tracks and optimizes for:
- **Primary**: Lunch capacity > 60% (currently 40%)
- **Secondary**: Private events = 2/week ($10K/month)
- **Email**: 40% open rate (segmented by behavior)
- **Loyalty**: 75% retention rate
- **ROI**: > 8,000% on $278 investment

---

## 🎯 THE GOLDEN RULE

**Every line of code must answer YES to:**
1. Does it help fill empty seats?
2. Is it within $278/month budget?
3. Does it run locally?
4. Does it use TOAST data?
5. Does it respect email frequency rules?

If ANY answer is NO → It gets blocked automatically.

---

## 🔧 MAINTENANCE SCHEDULE (Automated)

```cron
# Weekly (Sundays 3 AM)
0 3 * * 0 python3 maintenance/update_segments.py
0 3 * * 0 python3 maintenance/clean_database.py
0 3 * * 0 python3 maintenance/check_drift.py

# Monthly (1st of month)
0 0 1 * * python3 maintenance/generate_roi_report.py
0 0 1 * * python3 maintenance/budget_reconciliation.py

# Quarterly
0 0 1 */3 * python3 maintenance/full_system_audit.py
```

---

Remember: **The system runs itself.** Your only job is to monitor the daily reports and ensure Claude Code stays within the constraints when you need manual changes.

Last Updated: 2024-12-24
Next Review: Automated quarterly audit