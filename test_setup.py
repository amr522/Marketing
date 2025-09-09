#!/usr/bin/env python3
"""
41 BISTRO SETUP TESTER
Tests all credentials and connections
"""

import os
import sys
from dotenv import load_dotenv
import requests
from datetime import datetime

# Load environment variables
load_dotenv()

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO SETUP TEST                              ║
║   Testing credentials and connections               ║
╚══════════════════════════════════════════════════════╝
""")

# Test results
results = {
    "✅ Success": [],
    "❌ Failed": [],
    "⚠️ Warning": []
}

# 1. Test Brevo Email
print("\n1️⃣ Testing Brevo Email API...")
brevo_key = os.getenv('BREVO_API_KEY')
if brevo_key:
    try:
        response = requests.get(
            'https://api.brevo.com/v3/account',
            headers={'api-key': brevo_key}
        )
        if response.status_code == 200:
            data = response.json()
            results["✅ Success"].append(f"Brevo: Connected! Credits: {data.get('credits', 'N/A')}")
            print(f"   ✅ Brevo connected! Account: {data.get('email', 'N/A')}")
        else:
            results["❌ Failed"].append(f"Brevo: API error {response.status_code}")
            print(f"   ❌ Brevo API error: {response.status_code}")
    except Exception as e:
        results["❌ Failed"].append(f"Brevo: {str(e)}")
        print(f"   ❌ Brevo error: {e}")
else:
    results["❌ Failed"].append("Brevo: No API key")
    print("   ❌ Brevo API key not found")

# 2. Test Anthropic (Claude)
print("\n2️⃣ Testing Anthropic (Claude) API...")
anthropic_key = os.getenv('ANTHROPIC_API_KEY')
if anthropic_key and anthropic_key != 'MISSING_PLEASE_ADD':
    try:
        # Note: Anthropic doesn't have a simple health endpoint, so we'll just validate the key format
        if anthropic_key.startswith('sk-'):
            results["✅ Success"].append("Anthropic: API key format valid")
            print("   ✅ Anthropic API key format valid")
        else:
            results["⚠️ Warning"].append("Anthropic: Unusual key format")
            print("   ⚠️ Anthropic key has unusual format")
    except Exception as e:
        results["❌ Failed"].append(f"Anthropic: {str(e)}")
        print(f"   ❌ Anthropic error: {e}")
else:
    results["⚠️ Warning"].append("Anthropic: Not configured yet")
    print("   ⚠️ Anthropic API key not added yet")

# 3. Test TOAST (if available)
print("\n3️⃣ Testing TOAST POS API...")
toast_token = os.getenv('TOAST_API_TOKEN')
if toast_token and toast_token != 'TO_BE_EXTRACTED':
    try:
        response = requests.get(
            'https://api.toasttab.com/config/v2/restaurants',
            headers={'Authorization': f'Bearer {toast_token}'}
        )
        if response.status_code == 200:
            results["✅ Success"].append("TOAST: Connected!")
            print("   ✅ TOAST API connected!")
        else:
            results["❌ Failed"].append(f"TOAST: API error {response.status_code}")
            print(f"   ❌ TOAST API error: {response.status_code}")
    except Exception as e:
        results["❌ Failed"].append(f"TOAST: {str(e)}")
        print(f"   ❌ TOAST error: {e}")
else:
    results["⚠️ Warning"].append("TOAST: Waiting for extraction")
    print("   ⚠️ TOAST credentials not extracted yet")

# 4. Test Local PostgreSQL
print("\n4️⃣ Testing Local PostgreSQL...")
try:
    import psycopg2
    conn = psycopg2.connect(
        host="localhost",
        database="bistro_marketing",
        user="postgres"
    )
    conn.close()
    results["✅ Success"].append("PostgreSQL: Database ready")
    print("   ✅ PostgreSQL database connected!")
except ImportError:
    results["⚠️ Warning"].append("PostgreSQL: psycopg2 not installed")
    print("   ⚠️ psycopg2 not installed - run: pip install psycopg2-binary")
except Exception as e:
    if "does not exist" in str(e):
        results["⚠️ Warning"].append("PostgreSQL: Database not created")
        print("   ⚠️ Database not created yet - run: createdb bistro_marketing")
    else:
        results["❌ Failed"].append(f"PostgreSQL: {str(e)}")
        print(f"   ❌ PostgreSQL error: {e}")

# 5. Test Ollama
print("\n5️⃣ Testing Ollama (Local AI)...")
try:
    response = requests.get('http://localhost:11434/api/tags')
    if response.status_code == 200:
        models = response.json().get('models', [])
        model_names = [m['name'] for m in models]
        if any('qwen' in m.lower() for m in model_names):
            results["✅ Success"].append("Ollama: QWEN installed")
            print("   ✅ Ollama running with QWEN!")
        else:
            results["⚠️ Warning"].append("Ollama: QWEN not installed yet")
            print(f"   ⚠️ Ollama running but QWEN not installed. Models: {', '.join(model_names[:3])}")
    else:
        results["❌ Failed"].append("Ollama: Not responding")
        print("   ❌ Ollama not responding")
except Exception as e:
    results["❌ Failed"].append("Ollama: Not running")
    print("   ❌ Ollama not running - run: ollama serve")

# 6. Check business info
print("\n6️⃣ Checking Business Configuration...")
business_email = os.getenv('BUSINESS_EMAIL')
if business_email == 'chef@41bistro.com':
    results["✅ Success"].append("Business: Email configured")
    print("   ✅ Business email: chef@41bistro.com")
else:
    results["⚠️ Warning"].append("Business: Email not set")
    print("   ⚠️ Business email not configured")

# Summary
print("\n" + "="*50)
print("📊 SETUP SUMMARY")
print("="*50)

for status, items in results.items():
    if items:
        print(f"\n{status}:")
        for item in items:
            print(f"  • {item}")

# Overall status
total_checks = sum(len(items) for items in results.values())
success_count = len(results["✅ Success"])
critical_apis = ["Brevo", "TOAST", "PostgreSQL"]
critical_ready = sum(1 for item in results["✅ Success"] if any(api in item for api in critical_apis))

print("\n" + "="*50)
if success_count >= 3:
    print("🚀 READY TO START! Core systems operational.")
    print(f"   {success_count}/{total_checks} checks passed")
elif success_count >= 2:
    print("⚠️ PARTIALLY READY. Can start with limited functionality.")
    print(f"   {success_count}/{total_checks} checks passed")
else:
    print("❌ NOT READY. Need more setup.")
    print(f"   {success_count}/{total_checks} checks passed")

print("\n📝 Next Steps:")
if "Anthropic" not in str(results["✅ Success"]):
    print("  1. Add Anthropic API key to .env file")
if "TOAST" not in str(results["✅ Success"]):
    print("  2. Run credential_scraper.py to extract TOAST credentials")
if "PostgreSQL" not in str(results["✅ Success"]):
    print("  3. Create database: createdb bistro_marketing")
if "QWEN" not in str(results["✅ Success"]):
    print("  4. Install QWEN: ollama pull qwen2:7b")

print("\n✅ When ready, run: python3 autonomous_dev.py")
print("="*50)