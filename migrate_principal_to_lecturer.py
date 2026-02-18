"""
Update Principal user to Lecturer role
This migration script converts Dr. Chandrajit Mohan from principal to lecturer
"""
from app import app, db
from models import User

def update_principal_to_lecturer():
    with app.app_context():
        print("🔄 Migrating Principal to Lecturer...")
        
        # Find the principal user
        principal_user = User.query.filter_by(role='principal').first()
        
        if principal_user:
            print(f"   Found: {principal_user.username} (Principal)")
            principal_user.role = 'lecturer'
            db.session.commit()
            print(f"   ✅ Converted {principal_user.username} to Lecturer")
        else:
            print("   ℹ️  No principal user found (already migrated or doesn't exist)")
        
        print("✅ Migration Complete!")

if __name__ == '__main__':
    update_principal_to_lecturer()
