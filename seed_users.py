from app import app, db
from models import User
from werkzeug.security import generate_password_hash

def seed_users():
    with app.app_context():
        # Define users: (Username, Role)
        users = [
            # Bank
            ("Blockchain Centre", "bank"),
            
            # Lecturers (including former Principal - now Senior Lecturer)
            ("Dr. Chandrajit Mohan", "lecturer"),
            ("Arvind G", "lecturer"),
            ("Shivaprasad D L", "lecturer"),
            ("Suchithra N", "lecturer"),
            ("Minu B V", "lecturer"),
            ("Yashaswini K", "lecturer"),
            ("Abhilasha C", "lecturer"),
            ("Yashaswini B", "lecturer"),
            
            # Students
            ("KIRAN", "student"),
            ("Vidyashree C", "student"),
            ("Sunil V", "student"),
            ("Kushal", "student"),
            ("Rudani Jay Kumar", "student"),
            
            # Merchants
            ("Library", "merchant"),
            ("Canteen", "merchant"),
            ("Stationary", "merchant"),
            ("Event", "merchant")
        ]

        print("🌱 Seeding Users...")
        default_password = "123456"
        hashed_pw = generate_password_hash(default_password, method='pbkdf2:sha256')

        for username, role in users:
            # Check if user exists
            existing_user = User.query.filter_by(username=username).first()
            if not existing_user:
                new_user = User(
                    username=username, 
                    password=hashed_pw, 
                    role=role, 
                    is_approved=True  # Auto-approve so they can login immediately
                )
                db.session.add(new_user)
                print(f"   [+] Created {role}: {username}")
            else:
                print(f"   [.] Exists {role}: {username}")

        db.session.commit()
        print("✅ Database Seeding Complete!")

if __name__ == '__main__':
    seed_users()
