"""
Add Payment table to production database
Run this after deploying payment gateway code
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def update_production_db():
    """Add Payment model to production database"""
    
    db_url = os.environ.get('POSTGRES_URL') or os.environ.get('DATABASE_URL')
    if not db_url:
        print("❌ Error: No database URL found!")
        print("Set POSTGRES_URL environment variable")
        sys.exit(1)
    
    print(f"📦 Connecting to database...")
    print(f"   Using: {db_url.split('@')[1] if '@' in db_url else 'database'}")
    
    from app import app, db
    
    with app.app_context():
        print("🔨 Creating/updating database tables...")
        db.create_all()
        print("✅ Database updated successfully!")
        
        # Verify Payment table exists
        from models import Payment
        payment_count = Payment.query.count()
        print(f"✅ Payment table exists with {payment_count} records")
        
        print("\n🎉 Production database is ready for payments!")

if __name__ == '__main__':
    update_production_db()
