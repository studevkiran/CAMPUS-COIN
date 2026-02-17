"""
Database Setup Script for Vercel Postgres

Run this AFTER deploying to Vercel with Postgres connected.
This initializes the database tables.

Usage:
  1. Set POSTGRES_URL environment variable locally or use .env
  2. Run: python setup_production_db.py
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def setup_database():
    """Initialize database tables for production"""
    
    # Check if database URL is set
    db_url = os.environ.get('POSTGRES_URL') or os.environ.get('DATABASE_URL')
    if not db_url:
        print("❌ Error: No database URL found!")
        print("Set POSTGRES_URL or DATABASE_URL environment variable")
        print("\nExample:")
        print("export POSTGRES_URL='postgresql://user:pass@host:5432/dbname'")
        sys.exit(1)
    
    print(f"📦 Connecting to database...")
    print(f"   Using: {db_url.split('@')[1] if '@' in db_url else 'database'}")
    
    # Import app and db
    from app import app, db
    
    with app.app_context():
        print("🔨 Creating database tables...")
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Check if we need to seed initial data
        from models import User
        admin_exists = User.query.filter_by(role='admin').first()
        
        if not admin_exists:
            print("\n📝 No admin user found. Would you like to create one?")
            print("   Run: python seed_users.py")
        else:
            print(f"\n✅ Admin user exists: {admin_exists.username}")
        
        print("\n🎉 Database setup complete!")

if __name__ == '__main__':
    setup_database()
