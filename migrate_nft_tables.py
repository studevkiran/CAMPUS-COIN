"""
NFT and Competition Database Migration Script
Run this to add NFT and Competition tables to existing database
"""

from app import app, db
from models import User, Competition, NFT
from datetime import datetime

def migrate_nft_tables():
    """Add NFT and Competition tables to database"""
    with app.app_context():
        print("🚀 Starting NFT & Competition table migration...")
        
        try:
            # Create all tables (will only create missing ones)
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Verify tables exist
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            if 'competition' in tables:
                print("✅ Competition table created")
            else:
                print("❌ Competition table not found")
                
            if 'nft' in tables:
                print("✅ NFT table created")
            else:
                print("❌ NFT table not found")
            
            # Show table counts
            competition_count = Competition.query.count()
            nft_count = NFT.query.count()
            user_count = User.query.count()
            
            print(f"\n📊 Current Database Status:")
            print(f"   - Users: {user_count}")
            print(f"   - Competitions: {competition_count}")
            print(f"   - NFTs: {nft_count}")
            
            print("\n✨ Migration completed successfully!")
            print("🎉 You can now create competitions and award NFT certificates!")
            
        except Exception as e:
            print(f"❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    migrate_nft_tables()
