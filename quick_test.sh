#!/bin/bash
# QUICK TEST FOR 41 BISTRO SETUP

echo "╔══════════════════════════════════════════════════════╗"
echo "║   41 BISTRO QUICK SETUP TEST                        ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Load .env file
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ .env file loaded"
else
    echo "❌ .env file not found"
fi

echo ""
echo "1️⃣ Testing Brevo Email API..."
if [ ! -z "$BREVO_API_KEY" ]; then
    RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" \
        -H "api-key: $BREVO_API_KEY" \
        https://api.brevo.com/v3/account)
    if [ "$RESPONSE" = "200" ]; then
        echo "   ✅ Brevo API connected!"
    else
        echo "   ❌ Brevo API error: HTTP $RESPONSE"
    fi
else
    echo "   ❌ Brevo API key not found"
fi

echo ""
echo "2️⃣ Checking Anthropic API key..."
if [ ! -z "$ANTHROPIC_API_KEY" ] && [ "$ANTHROPIC_API_KEY" != "MISSING_PLEASE_ADD" ]; then
    echo "   ✅ Anthropic API key configured"
else
    echo "   ⚠️ Anthropic API key not added yet"
    echo "   📝 Add it manually from https://console.anthropic.com/"
fi

echo ""
echo "3️⃣ Checking TOAST credentials..."
if [ ! -z "$TOAST_API_TOKEN" ] && [ "$TOAST_API_TOKEN" != "TO_BE_EXTRACTED" ]; then
    echo "   ✅ TOAST credentials found"
else
    echo "   ⚠️ TOAST credentials not extracted yet"
    echo "   📝 Run: python3 credential_scraper.py"
fi

echo ""
echo "4️⃣ Testing PostgreSQL..."
if pg_isready -h localhost > /dev/null 2>&1; then
    echo "   ✅ PostgreSQL is running"
    
    # Check if database exists
    if psql -h localhost -U postgres -lqt | cut -d \| -f 1 | grep -qw bistro_marketing; then
        echo "   ✅ Database 'bistro_marketing' exists"
    else
        echo "   ⚠️ Database not created yet"
        echo "   📝 Run: createdb bistro_marketing"
    fi
else
    echo "   ❌ PostgreSQL not running"
    echo "   📝 Run: brew services start postgresql@14"
fi

echo ""
echo "5️⃣ Testing Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "   ✅ Ollama is running"
    
    # Check for QWEN model
    if ollama list | grep -q "qwen"; then
        echo "   ✅ QWEN model installed"
    else
        echo "   ⚠️ QWEN not installed yet"
        echo "   📝 Run: ollama pull qwen2:7b"
    fi
else
    echo "   ❌ Ollama not running"
    echo "   📝 Run: ollama serve"
fi

echo ""
echo "6️⃣ Business Configuration..."
echo "   📧 Email: chef@41bistro.com"
echo "   🕐 Hours: 11:00 AM - 10:00 PM daily"
echo "   📍 Address: 19050 S Tamiami Trail, Fort Myers, FL"

echo ""
echo "════════════════════════════════════════════════════════"
echo "📊 SUMMARY"
echo "════════════════════════════════════════════════════════"

# Count successes
SUCCESS=0
if [ ! -z "$BREVO_API_KEY" ]; then ((SUCCESS++)); fi
if [ ! -z "$ANTHROPIC_API_KEY" ] && [ "$ANTHROPIC_API_KEY" != "MISSING_PLEASE_ADD" ]; then ((SUCCESS++)); fi
if [ ! -z "$TOAST_API_TOKEN" ] && [ "$TOAST_API_TOKEN" != "TO_BE_EXTRACTED" ]; then ((SUCCESS++)); fi
if pg_isready -h localhost > /dev/null 2>&1; then ((SUCCESS++)); fi
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then ((SUCCESS++)); fi

echo ""
if [ $SUCCESS -ge 3 ]; then
    echo "🚀 READY TO START! ($SUCCESS/5 systems ready)"
    echo "   You can begin autonomous development"
elif [ $SUCCESS -ge 2 ]; then
    echo "⚠️ PARTIALLY READY ($SUCCESS/5 systems ready)"
    echo "   Can start with limited functionality"
else
    echo "❌ NOT READY ($SUCCESS/5 systems ready)"
    echo "   Need more setup before starting"
fi

echo ""
echo "📝 To complete setup:"
echo "   1. Add Anthropic API key to .env"
echo "   2. Run credential scraper for TOAST"
echo "   3. Ensure PostgreSQL is running"
echo "   4. Install QWEN model"
echo ""
echo "✅ When ready, run: ./claude_session.sh"
echo "════════════════════════════════════════════════════════"