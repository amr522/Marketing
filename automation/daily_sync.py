#!/usr/bin/env python3
"""
DAILY SYNC - Runs automatically at 2 AM
Zero human intervention required
"""

import os
import sys
import json
import psycopg2
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from integrations.toast_api import ToastAPI
from integrations.opentable_api import OpenTableAPI
from integrations.resy_booking import ResyBookingLinks

class DailySync:
    """Autonomous daily sync with all platforms"""
    
    def __init__(self):
        # Load constraints from .claude file
        self.config_file = Path(__file__).parent.parent / ".claude"
        self.validate_constraints()
        
        # Initialize connections
        self.toast = ToastAPI()
        self.opentable = OpenTableAPI()
        self.resy = ResyBookingLinks()
        self.db = self.connect_db()
        
    def validate_constraints(self):
        """Ensure we're following the plan exactly"""
        with open(self.config_file, 'r') as f:
            config = f.read()
            
        # Verify critical constraints
        assert "$278/month" in config, "Budget constraint missing"
        assert "Local hosting only" in config, "Local hosting constraint missing"
        assert "TOAST POS is source of truth" in config, "TOAST priority missing"
        
        print("✅ Constraints validated - proceeding with plan")
    
    def connect_db(self):
        """Connect to LOCAL PostgreSQL only"""
        return psycopg2.connect(
            host="localhost",  # LOCAL ONLY
            database="bistro_marketing",
            user="postgres",
            password=""  # Local = no password needed
        )
    
    def sync_customers(self):
        """Pull yesterday's customers from all sources"""
        yesterday = datetime.now() - timedelta(days=1)
        
        # 1. TOAST is primary source
        toast_customers = self.toast.get_daily_customers(yesterday)
        print(f"📥 TOAST: {len(toast_customers)} customers")
        
        # 2. OpenTable secondary
        opentable_guests = self.opentable.export_daily_guests()
        print(f"📥 OpenTable: {len(opentable_guests)} guests")
        
        # 3. Merge and deduplicate
        all_customers = self.merge_customers(toast_customers, opentable_guests)
        
        # 4. Analyze visit patterns for segmentation
        for customer in all_customers:
            customer['segment'] = self.determine_segment(customer)
        
        # 5. Store in LOCAL database
        self.store_customers(all_customers)
        
        return len(all_customers)
    
    def determine_segment(self, customer):
        """Segment based on ACTUAL visit time (not random)"""
        visit_hour = customer.get('visit_time', '18:00').split(':')[0]
        visit_hour = int(visit_hour)
        
        if 11 <= visit_hour <= 16:
            return 'lunch_regular'
        elif 17 <= visit_hour <= 22:
            return 'dinner_regular'
        else:
            return 'mixed_visitor'
    
    def merge_customers(self, toast, opentable):
        """Merge with TOAST as primary source"""
        merged = {}
        
        # TOAST is truth
        for customer in toast:
            key = customer.get('email', customer.get('phone', ''))
            if key:
                merged[key] = customer
        
        # Add OpenTable if new
        for guest in opentable:
            key = guest.get('email', guest.get('phone', ''))
            if key and key not in merged:
                merged[key] = guest
        
        return list(merged.values())
    
    def store_customers(self, customers):
        """Store in LOCAL PostgreSQL"""
        cursor = self.db.cursor()
        
        for customer in customers:
            # Upsert customer
            cursor.execute("""
                INSERT INTO customers (
                    email, phone, name, segment, 
                    last_visit, total_spent, visit_count,
                    favorite_items, source
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (email) DO UPDATE SET
                    last_visit = EXCLUDED.last_visit,
                    total_spent = customers.total_spent + EXCLUDED.total_spent,
                    visit_count = customers.visit_count + 1,
                    segment = EXCLUDED.segment
            """, (
                customer.get('email'),
                customer.get('phone'),
                customer.get('name'),
                customer.get('segment'),
                customer.get('last_visit'),
                customer.get('total_spent', 0),
                customer.get('visit_count', 1),
                json.dumps(customer.get('favorite_items', [])),
                customer.get('source', 'TOAST')
            ))
        
        self.db.commit()
        print(f"💾 Stored {len(customers)} customers locally")
    
    def generate_summary(self, count):
        """Generate summary for logs"""
        summary = {
            "date": datetime.now().isoformat(),
            "customers_synced": count,
            "source": "Automated daily sync",
            "storage": "Local PostgreSQL",
            "cost": "$0 (local hosting)",
            "next_run": "Tomorrow 2 AM"
        }
        
        with open("daily_sync_log.json", 'a') as f:
            f.write(json.dumps(summary) + "\n")
        
        return summary

if __name__ == "__main__":
    print("""
    ════════════════════════════════════════
    41 BISTRO DAILY SYNC - 2:00 AM
    Budget: $278/month | Local Only
    ════════════════════════════════════════
    """)
    
    try:
        sync = DailySync()
        count = sync.sync_customers()
        summary = sync.generate_summary(count)
        
        print(f"""
        ✅ SYNC COMPLETE
        Customers: {count}
        Segments: Updated based on visit times
        Storage: Local PostgreSQL
        Cost: $0
        Next run: Tomorrow 2 AM
        """)
        
    except Exception as e:
        # Log error but don't crash
        with open("sync_errors.log", 'a') as f:
            f.write(f"[{datetime.now()}] Error: {str(e)}\n")
        
        print(f"❌ Sync failed: {e}")
        print("Will retry tomorrow at 2 AM")