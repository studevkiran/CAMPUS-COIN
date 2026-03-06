"""
Expand password field VARCHAR(150) -> VARCHAR(255) to support scrypt hashing
Run this in production database before creating conservation users
"""

from app import app, db
from sqlalchemy import text

def expand_password_field():
    """Increase password field size from 150 to 255 characters"""
    
    with app.app_context():
        print("🔧 Expanding password field in User table...")
        print("=" * 60)
        
        try:
            # Check current table structure
            result = db.session.execute(text("""
                SELECT column_name, character_maximum_length 
                FROM information_schema.columns 
                WHERE table_name = 'user' AND column_name = 'password'
            """))
            current = result.fetchone()
            
            if current:
                print(f"📊 Current password field length: {current[1]} characters")
            
            # Expand password field
            db.session.execute(text("""
                ALTER TABLE "user" 
                ALTER COLUMN password TYPE VARCHAR(255)
            """))
            
            db.session.commit()
            
            # Verify change
            result = db.session.execute(text("""
                SELECT column_name, character_maximum_length 
                FROM information_schema.columns 
                WHERE table_name = 'user' AND column_name = 'password'
            """))
            updated = result.fetchone()
            
            print(f"✅ Password field expanded to: {updated[1]} characters")
            print("\n" + "=" * 60)
            print("✅ Migration complete! You can now create users with longer passwords.")
            print("   Run: python3 create_conservation_users.py")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error: {e}")
            print("\nTip: Make sure you're connected to the production database.")
            print("Check your .env file for DATABASE_URL environment variable.")

if __name__ == '__main__':
    expand_password_field()
