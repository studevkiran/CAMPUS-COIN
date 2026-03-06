"""
Create Conservation-Themed Users for INNOTHON 2026 Demo
Replaces old education usernames with conservation officer/store names
"""

from app import app, db, User, UserProfile
from werkzeug.security import generate_password_hash

def create_conservation_users():
    """Create all conservation-themed users for hackathon demo"""
    
    with app.app_context():
        print("🦩 Creating Conservation Users for EcoStork Token Demo")
        print("=" * 60)
        
        # Keep admin as-is
        admin = User.query.filter_by(username='Chirag Modi', role='bank').first()
        if not admin:
            print("⚠️  Admin 'Chirag Modi' not found - creating...")
            admin = User(
                username='Chirag Modi',
                password=generate_password_hash('8080053822', method='pbkdf2:sha256'),
                role='bank',
                is_approved=True
            )
            db.session.add(admin)
            db.session.flush()
            
            admin_profile = UserProfile(
                user_id=admin.id,
                full_name='Chirag Modi',
                email='chirag.modi@ecostork.org',
                mobile_number='8080053822'
            )
            db.session.add(admin_profile)
            print("✅ Created Chirag Modi (Blockchain Centre Admin)")
        else:
            print("✅ Chirag Modi exists (Blockchain Centre Admin)")
        
        # Conservation Officers (Lecturer role)
        officers = [
            {
                'username': 'Mandya Officer',
                'full_name': 'Municipal Officer Mandya',
                'department': 'Municipal Corporation',
                'employee_id': 'MUN-001'
            },
            {
                'username': 'Forest Ranger',
                'full_name': 'Forest Ranger Kokkare Bellur',
                'department': 'Forest Department',
                'employee_id': 'FR-001'
            },
            {
                'username': 'Wildlife Officer',
                'full_name': 'Wildlife Conservation Officer',
                'department': 'Forest Department',
                'employee_id': 'WO-001'
            },
            {
                'username': 'Dr. Researcher',
                'full_name': 'Dr. Conservation Researcher',
                'department': 'Research Department',
                'employee_id': 'RES-001'
            }
        ]
        
        print("\n📋 Forest Officers:")
        for officer in officers:
            existing = User.query.filter_by(username=officer['username']).first()
            if existing:
                print(f"   ⚠️  {officer['username']} already exists")
                continue
            
            new_user = User(
                username=officer['username'],
                password=generate_password_hash('123456', method='pbkdf2:sha256'),
                role='lecturer',
                is_approved=True
            )
            db.session.add(new_user)
            db.session.flush()
            
            profile = UserProfile(
                user_id=new_user.id,
                full_name=officer['full_name'],
                department=officer['department'],
                employee_id=officer['employee_id'],
                email=f"{officer['employee_id'].lower()}@ecostork.org",
                mobile_number='9876543210'
            )
            db.session.add(profile)
            print(f"   ✅ Created {officer['username']}")
        
        # Tourists/Participants (Student role) - Keep some existing for demo continuity
        tourists = [
            {
                'username': 'Rajesh Kumar',
                'full_name': 'Rajesh Kumar',
                'register_number': 'TOUR-001',
                'course': 'tourist'
            },
            {
                'username': 'Priya Sharma',
                'full_name': 'Priya Sharma',
                'register_number': 'TOUR-002',
                'course': 'tourist'
            },
            {
                'username': 'Nature Club',
                'full_name': 'Nature Club MITFGC',
                'register_number': 'YOUTH-001',
                'course': 'youth'
            },
            {
                'username': 'Wildlife Club',
                'full_name': 'Wildlife Conservation Club',
                'register_number': 'YOUTH-002',
                'course': 'youth'
            },
            {
                'username': 'Ramesh',
                'full_name': 'Ramesh Gowda',
                'register_number': 'VILL-001',
                'course': 'villager'
            },
            {
                'username': 'Lakshmi',
                'full_name': 'Lakshmi Devi',
                'register_number': 'VILL-002',
                'course': 'villager'
            }
        ]
        
        print("\n🌍 Tourists/Villagers/Youth:")
        for tourist in tourists:
            existing = User.query.filter_by(username=tourist['username']).first()
            if existing:
                print(f"   ⚠️  {tourist['username']} already exists")
                continue
            
            new_user = User(
                username=tourist['username'],
                password=generate_password_hash('123456', method='pbkdf2:sha256'),
                role='student',
                is_approved=True
            )
            db.session.add(new_user)
            db.session.flush()
            
            profile = UserProfile(
                user_id=new_user.id,
                full_name=tourist['full_name'],
                register_number=tourist['register_number'],
                course=tourist['course'],
                email=f"{tourist['register_number'].lower().replace('-', '')}@ecostork.org",
                mobile_number='9876543210'
            )
            db.session.add(profile)
            print(f"   ✅ Created {tourist['username']}")
        
        # Village Stores (Merchant role)
        stores = [
            {
                'username': 'Clothes Shop',
                'shop_name': 'Kokkare Bellur Clothes Shop',
                'owner_name': 'Manjunath'
            },
            {
                'username': 'Village Hotel',
                'shop_name': 'Bellur Village Hotel',
                'owner_name': 'Kavitha'
            },
            {
                'username': 'Forest Merchandise Store',
                'shop_name': 'Forest Merchandise & Souvenirs',
                'owner_name': 'Suresh'
            }
        ]
        
        print("\n🏪 Village Stores:")
        for store in stores:
            existing = User.query.filter_by(username=store['username']).first()
            if existing:
                print(f"   ⚠️  {store['username']} already exists")
                continue
            
            new_user = User(
                username=store['username'],
                password=generate_password_hash('123456', method='pbkdf2:sha256'),
                role='merchant',
                is_approved=True
            )
            db.session.add(new_user)
            db.session.flush()
            
            profile = UserProfile(
                user_id=new_user.id,
                full_name=store['owner_name'],
                shop_name=store['shop_name'],
                owner_name=store['owner_name'],
                email=f"{store['username'].lower().replace(' ', '')}@ecostork.org",
                mobile_number='9876543210'
            )
            db.session.add(profile)
            print(f"   ✅ Created {store['username']}")
        
        db.session.commit()
        
        print("\n" + "=" * 60)
        print("✅ Conservation users created successfully!")
        print("\n📋 LOGIN CREDENTIALS:")
        print("   Admin: Chirag Modi / 8080053822")
        print("   All Others: username / 123456")
        print("\n🔗 Login at: https://campus-coin-kohl.vercel.app/login")

if __name__ == '__main__':
    try:
        create_conservation_users()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
