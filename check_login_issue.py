#!/usr/bin/env python3
"""
Diagnose login issues - Check what users exist in the database
"""
from app import app, db
from models import User
from werkzeug.security import check_password_hash

def check_login_issue():
    with app.app_context():
        print("=" * 70)
        print("🔍 DIAGNOSING LOGIN ISSUE")
        print("=" * 70)
        
        # Check all users
        all_users = User.query.all()
        print(f"\n📊 Total Users in Database: {len(all_users)}")
        
        if len(all_users) == 0:
            print("\n❌ DATABASE IS EMPTY!")
            print("   The database has no users. You need to run: python3 seed_users.py")
            print("\n💡 Solution:")
            print("   1. Run: python3 seed_users.py")
            print("   2. Try login again")
            return
        
        # Check bank users
        print("\n🏦 Bank Users:")
        bank_users = User.query.filter_by(role='bank').all()
        if not bank_users:
            print("   ❌ No bank users found!")
        else:
            for user in bank_users:
                print(f"   ✅ {user.username} (ID: {user.id}, Approved: {user.is_approved})")
        
        # Check if Chirag Modi exists
        print("\n🔍 Checking Chirag Modi specifically:")
        chirag = User.query.filter_by(username='Chirag Modi').first()
        
        if chirag:
            print(f"   ✅ User exists!")
            print(f"   • Username: {chirag.username}")
            print(f"   • Role: {chirag.role}")
            print(f"   • Approved: {chirag.is_approved}")
            print(f"   • ID: {chirag.id}")
            
            # Test password
            print("\n🔐 Testing Password: 8080053822")
            password_correct = check_password_hash(chirag.password, '8080053822')
            if password_correct:
                print("   ✅ Password is CORRECT!")
                print("\n✅ Chirag Modi should be able to login!")
                print("\n🧪 Test Login:")
                print("   • URL: https://campus-coin-kohl.vercel.app/login")
                print("   • Username: Chirag Modi")
                print("   • Password: 8080053822")
            else:
                print("   ❌ Password is WRONG in database!")
                print("   💡 Solution: Run python3 seed_users.py to update password")
        else:
            print("   ❌ Chirag Modi does NOT exist in database!")
            print("\n💡 Solution:")
            print("   1. Run: python3 seed_users.py")
            print("   2. This will create Chirag Modi with password: 8080053822")
        
        # Check other users
        print("\n👥 Other Users:")
        students = User.query.filter_by(role='student').count()
        lecturers = User.query.filter_by(role='lecturer').count()
        merchants = User.query.filter_by(role='merchant').count()
        print(f"   • Students: {students}")
        print(f"   • Lecturers: {lecturers}")
        print(f"   • Merchants: {merchants}")
        
        print("\n" + "=" * 70)
        print("📋 DIAGNOSIS COMPLETE")
        print("=" * 70)

if __name__ == '__main__':
    try:
        check_login_issue()
    except Exception as e:
        print(f"\n❌ Error running diagnosis: {e}")
        print("\n💡 This might mean:")
        print("   1. Flask app not configured properly")
        print("   2. Database connection issue")
        print("   3. Missing dependencies")
