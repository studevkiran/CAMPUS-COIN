from app import app, db
from models import User
from werkzeug.security import generate_password_hash

def seed_users():
    with app.app_context():
        # Define users: (Username, Role, Custom_Password)
        # Format: (username, role, password) - if password is None, use default
        users = [
            # Bank Admin (Blockchain Centre Chairman)
            # ("Blockchain Centre", "bank", None),  # REMOVED - Only Chirag Modi as admin
            ("Chirag Modi", "bank", "8080053822"),  # Bank Administrator - Custom password: his phone number
            # Role: Blockchain Centre Chairman - Mints coins, manages all accounts, approves transactions
            
            # Lecturers (including former Principal - now Senior Lecturer)
            ("Dr. Chandrajit Mohan", "lecturer", None),
            ("Arvind G", "lecturer", None),
            ("Shivaprasad D L", "lecturer", None),
            ("Suchithra N", "lecturer", None),
            ("Minu B V", "lecturer", None),
            ("Yashaswini K", "lecturer", None),
            ("Abhilasha C", "lecturer", None),
            ("Yashaswini B", "lecturer", None),
            
            # Students
            ("KIRAN", "student", None),
            ("Vidyashree C", "student", None),
            ("Sunil V", "student", None),
            ("Kushal", "student", None),
            ("Rudani Jay Kumar", "student", None),
            
            # Merchants
            ("Library", "merchant", None),
            ("Canteen", "merchant", None),
            ("Stationary", "merchant", None),
            ("Event", "merchant", None)
        ]

        print("🌱 Seeding Users...")
        default_password = "123456"
        default_hashed_pw = generate_password_hash(default_password, method='pbkdf2:sha256')

        for user_data in users:
            username = user_data[0]
            role = user_data[1]
            custom_password = user_data[2] if len(user_data) > 2 else None
            
            # Use custom password if provided, otherwise use default
            if custom_password:
                hashed_pw = generate_password_hash(custom_password, method='pbkdf2:sha256')
                password_display = custom_password
            else:
                hashed_pw = default_hashed_pw
                password_display = default_password
            
            # Check if user exists
            existing_user = User.query.filter_by(username=username).first()
            if not existing_user:
                # Set initial coins for Blockchain Centre (Chirag Modi)
                initial_coins = 10000 if username == "Chirag Modi" else 0
                
                new_user = User(
                    username=username, 
                    password=hashed_pw, 
                    role=role,
                    coins=initial_coins,
                    is_approved=True  # Auto-approve so they can login immediately
                )
                db.session.add(new_user)
                coins_msg = f" - {initial_coins} MET coins" if initial_coins > 0 else ""
                print(f"   [+] Created {role}: {username} (password: {password_display}){coins_msg}")
            else:
                # Update password if it's a custom one
                if custom_password:
                    existing_user.password = hashed_pw
                    # Also ensure Chirag Modi has initial coins if he exists
                    if username == "Chirag Modi" and existing_user.coins == 0:
                        existing_user.coins = 10000
                        print(f"   [↻] Updated {role}: {username} (password: {password_display}) - Added 10000 MET coins")
                    else:
                        print(f"   [↻] Updated {role}: {username} (password: {password_display})")
                else:
                    print(f"   [.] Exists {role}: {username}")

        db.session.commit()
        print("✅ Database Seeding Complete!")
        print("\n📋 Special Accounts:")
        print("   • Chirag Modi (Blockchain Centre Chairman)")
        print("     - Password: 8080053822")
        print("     - Role: Mints coins, manages accounts, approves transactions")
        print("     - Initial Reserve: 10,000 MET coins")

if __name__ == '__main__':
    seed_users()
