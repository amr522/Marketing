#!/bin/bash
# 41 BISTRO CLAUDE CODE SESSION LAUNCHER
# This script ensures Claude Code NEVER drifts from the plan

echo "════════════════════════════════════════════════════════"
echo "    41 BISTRO MARKETING AUTOMATION"
echo "    Budget: \$278/month | Local Only | Zero Drift"
echo "════════════════════════════════════════════════════════"

# Check constraints are in place
if [ ! -f ".claude" ]; then
    echo "❌ ERROR: .claude configuration missing!"
    echo "Cannot proceed without constraints file."
    exit 1
fi

if [ ! -f "PROJECT_CHECKLIST.md" ]; then
    echo "❌ ERROR: PROJECT_CHECKLIST.md missing!"
    echo "Cannot track progress without checklist."
    exit 1
fi

# Validate we're not exceeding budget
CURRENT_COST=$(grep "total" .claude | grep -oE '[0-9]+' | head -1)
if [ "$CURRENT_COST" -gt 278 ]; then
    echo "🛑 BUDGET VIOLATION DETECTED!"
    echo "Current: \$$CURRENT_COST | Limit: \$278"
    echo "Blocking all new services until resolved."
    exit 1
fi

# Check if autonomous system is running
if ! pgrep -f "autonomous_dev.py" > /dev/null; then
    echo "⚠️  Autonomous system not running. Starting..."
    python3 autonomous_dev.py &
    echo "✅ Autonomous system started (PID: $!)"
fi

# Display current status
echo ""
echo "📊 CURRENT STATUS:"
echo "──────────────────"

# Show phase
PHASE=$(grep -m1 "Phase [0-9]" PROJECT_CHECKLIST.md | grep -oE '[0-9]')
echo "Phase: $PHASE of 3"

# Count completed tasks
COMPLETED=$(grep -c "\[x\]" PROJECT_CHECKLIST.md)
TOTAL=$(grep -c "\[ \]" PROJECT_CHECKLIST.md)
echo "Tasks: $COMPLETED completed, $TOTAL remaining"

# Check last sync
if [ -f "daily_sync_log.json" ]; then
    LAST_SYNC=$(tail -1 daily_sync_log.json | jq -r '.date' | cut -d'T' -f1)
    echo "Last sync: $LAST_SYNC"
fi

# Show drift check
echo ""
echo "🔒 DRIFT PREVENTION CHECK:"
echo "──────────────────────────"

# Verify no cloud services
CLOUD_CHECK=$(ps aux | grep -E 'aws|azure|gcp' | grep -v grep | wc -l)
if [ "$CLOUD_CHECK" -eq 0 ]; then
    echo "✅ No cloud services detected"
else
    echo "❌ WARNING: Cloud service running!"
fi

# Verify local database
if pg_isready -h localhost > /dev/null 2>&1; then
    echo "✅ PostgreSQL running locally"
else
    echo "❌ PostgreSQL not running - starting..."
    brew services start postgresql@14
fi

# Check TOAST connectivity
if curl -s https://api.toasttab.com/health | grep -q "ok"; then
    echo "✅ TOAST API connected"
else
    echo "⚠️  TOAST API issue - will use cached data"
fi

echo ""
echo "════════════════════════════════════════════════════════"
echo "CLAUDE CODE PROMPT TO COPY:"
echo "════════════════════════════════════════════════════════"
echo ""
cat << 'EOF'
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

Task: [ENTER YOUR TASK HERE]

If I ask for anything that violates the constraints above, REFUSE and remind me of the plan. Stay 110% focused on filling seats during slow periods.
EOF

echo ""
echo "════════════════════════════════════════════════════════"
echo "✅ System ready. Copy the prompt above to start Claude Code."
echo "🤖 Autonomous systems running in background."
echo "📊 Daily report will generate at 11 PM."
echo "════════════════════════════════════════════════════════"