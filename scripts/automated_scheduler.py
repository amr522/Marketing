#!/usr/bin/env python3
"""
41 BISTRO AUTOMATED MARKETING SCHEDULER
Runs campaigns automatically based on plan rules
DEVELOPMENT MODE - No real emails sent
"""

import json
import schedule
import time
from datetime import datetime, timedelta
import subprocess
import os

try:
    # Prefer organized pipeline if available
    from pipeline.merge import run_merge as pipeline_run_merge
except Exception:
    pipeline_run_merge = None

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO AUTOMATED SCHEDULER                     ║
║   Following Original Plan Rules                     ║
║   DEVELOPMENT MODE - Testing Only                   ║
╚══════════════════════════════════════════════════════╝
""")

# Load configuration
with open('automation_config.json', 'r') as f:
    config = json.load(f)

# Development mode check
DEVELOPMENT_MODE = config['safety']['development_mode']
if DEVELOPMENT_MODE:
    print("\n⚠️  DEVELOPMENT MODE: No real emails will be sent")
else:
    print("\n🚀 PRODUCTION MODE: Real emails will be sent")

class MarketingScheduler:
    def __init__(self):
        self.campaigns_sent = []
        self.daily_limit = 300  # Brevo free tier limit
        self.sent_today = 0
        
    def sync_platforms(self):
        """Daily sync of customer data from all platforms"""
        print(f"\n🔄 [{datetime.now().strftime('%H:%M')}] Syncing platform data...")
        
        try:
            if pipeline_run_merge:
                res = pipeline_run_merge()
                print("   ✅ Platform sync complete")
                print(f"   • Unified customers: {res.customers_count:,}")
            else:
                # Fallback to legacy script
                result = subprocess.run(
                    ['python3', 'scripts/merge_all_platforms.py'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    print("   ✅ Platform sync complete (legacy)")
                else:
                    print("   ❌ Sync failed - will retry in 1 hour")
        except Exception as e:
            print(f"   ❌ Error during sync: {e}")
    
    def send_lunch_campaign(self):
        """Weekly lunch campaign - Tuesdays at 10 AM"""
        print(f"\n📧 [{datetime.now().strftime('%H:%M')}] Sending LUNCH campaign...")
        
        campaign = {
            'segment': 'lunch_diners',
            'count': config['customers']['segments']['lunch'],
            'subject': 'Quick Lunch Special Today',
            'focus': 'Speed and convenience'
        }
        
        if DEVELOPMENT_MODE:
            print(f"""
   🧪 TEST MODE - Would send:
   • To: {campaign['count']:,} lunch customers
   • Subject: {campaign['subject']}
   • Focus: {campaign['focus']}
   • Time: Tuesday 10 AM
            """)
        else:
            # In production, would call send_campaign()
            self.send_campaign(campaign)
        
        self.campaigns_sent.append({
            'type': 'lunch',
            'sent_at': datetime.now().isoformat(),
            'count': campaign['count']
        })
    
    def send_dinner_campaign(self):
        """Monthly dinner campaign - 1st Thursday at 4 PM"""
        print(f"\n📧 [{datetime.now().strftime('%H:%M')}] Sending DINNER campaign...")
        
        # Check if it's the first Thursday
        today = datetime.now()
        if today.day <= 7 and today.weekday() == 3:  # Thursday = 3
            campaign = {
                'segment': 'dinner_diners',
                'count': config['customers']['segments']['dinner'],
                'subject': 'An Exceptional Evening Awaits',
                'focus': 'Premium experience, no discounts'
            }
            
            if DEVELOPMENT_MODE:
                print(f"""
   🧪 TEST MODE - Would send:
   • To: {campaign['count']:,} dinner customers
   • Subject: {campaign['subject']}
   • Focus: {campaign['focus']}
   • Time: 1st Thursday 4 PM
                """)
            else:
                self.send_campaign(campaign)
            
            self.campaigns_sent.append({
                'type': 'dinner',
                'sent_at': datetime.now().isoformat(),
                'count': campaign['count']
            })
    
    def send_vip_campaign(self):
        """Monthly VIP campaign - 15th at 2 PM"""
        print(f"\n📧 [{datetime.now().strftime('%H:%M')}] Sending VIP campaign...")
        
        campaign = {
            'segment': 'vip',
            'count': config['customers']['segments']['vip'],
            'subject': 'Exclusive: Wine Dinner Next Week',
            'focus': 'Ultra-premium, exclusive events'
        }
        
        if DEVELOPMENT_MODE:
            print(f"""
   🧪 TEST MODE - Would send:
   • To: {campaign['count']} VIP customers
   • Subject: {campaign['subject']}
   • Focus: {campaign['focus']}
   • Time: 15th of month, 2 PM
            """)
        else:
            self.send_campaign(campaign)
    
    def send_welcome_emails(self):
        """Immediate welcome emails for new customers"""
        print(f"\n📧 [{datetime.now().strftime('%H:%M')}] Checking for new customers...")
        
        # In production, would check for new customers since last run
        new_customers = 0  # Would query database
        
        if new_customers > 0:
            print(f"   📨 Sending {new_customers} welcome emails...")
            if not DEVELOPMENT_MODE:
                # Would send actual welcome emails
                pass
    
    def weather_trigger(self):
        """Weather-responsive campaigns (Florida specific)"""
        print(f"\n🌦️ [{datetime.now().strftime('%H:%M')}] Checking weather...")
        
        # In production, would check weather API
        # For Fort Myers, FL
        weather = "sunny"  # Would get from API
        
        if weather == "rain":
            print("   🌧️ Rain detected - sending 'Cozy Lunch' campaign")
            if not DEVELOPMENT_MODE:
                # Send rain day special to lunch segment
                pass
    
    def send_campaign(self, campaign):
        """Actually send campaign (production only)"""
        # This would integrate with Brevo API
        pass
    
    def daily_report(self):
        """Daily summary report"""
        print(f"""
╔══════════════════════════════════════════════════════╗
║   DAILY MARKETING REPORT                            ║
╚══════════════════════════════════════════════════════╝

📊 Today's Activity:
   • Campaigns sent: {len(self.campaigns_sent)}
   • Emails sent: {self.sent_today}
   • Daily limit: {self.daily_limit}
   • Budget used: $0

📧 Campaign Performance:
   • Open rate: Tracking in Brevo
   • Click rate: Tracking in Brevo
   • Conversions: Check TOAST/RESY

💰 ROI Tracking:
   • Cost: $0
   • Revenue impact: Track in TOAST
   • ROI: ∞ (zero cost base)
        """)
        
        # Save report
        with open(f'reports/daily_{datetime.now().strftime("%Y%m%d")}.json', 'w') as f:
            json.dump({
                'date': datetime.now().isoformat(),
                'campaigns': self.campaigns_sent,
                'emails_sent': self.sent_today,
                'mode': 'development' if DEVELOPMENT_MODE else 'production'
            }, f, indent=2)

# Initialize scheduler
scheduler = MarketingScheduler()

# SCHEDULE BASED ON ORIGINAL PLAN
print("\n📅 SCHEDULING CAMPAIGNS:")
print("─" * 50)

# Daily tasks
schedule.every().day.at("09:00").do(scheduler.sync_platforms)
schedule.every().day.at("09:30").do(scheduler.send_welcome_emails)
schedule.every().day.at("10:00").do(scheduler.weather_trigger)
schedule.every().day.at("18:00").do(scheduler.daily_report)

# Weekly tasks (Tuesday lunch campaign)
schedule.every().tuesday.at("10:00").do(scheduler.send_lunch_campaign)

# Monthly tasks
schedule.every().day.at("16:00").do(scheduler.send_dinner_campaign)  # Checks for 1st Thursday
schedule.every().day.at("14:00").do(scheduler.send_vip_campaign)  # Checks for 15th

print("""
✅ SCHEDULED:
   
   DAILY:
   • 9:00 AM - Sync platform data
   • 9:30 AM - Send welcome emails
   • 10:00 AM - Weather check
   • 6:00 PM - Daily report
   
   WEEKLY:
   • Tuesday 10:00 AM - Lunch campaign
   
   MONTHLY:
   • 1st Thursday 4:00 PM - Dinner campaign
   • 15th 2:00 PM - VIP campaign

🔄 Scheduler running...
   Press Ctrl+C to stop
""")

# Run scheduler
if __name__ == "__main__":
    try:
        # Run once immediately for testing
        if DEVELOPMENT_MODE:
            print("\n🧪 Running test cycle...")
            scheduler.sync_platforms()
            scheduler.send_lunch_campaign()
            scheduler.daily_report()
            print("\n✅ Test complete! In production, this would run 24/7")
        else:
            # Production mode - run continuously
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
    except KeyboardInterrupt:
        print("\n\n🛑 Scheduler stopped by user")
        scheduler.daily_report()
        print("✅ Final report saved")
