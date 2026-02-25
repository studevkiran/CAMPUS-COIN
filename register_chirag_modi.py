#!/usr/bin/env python3
"""
Register Chirag Modi as Blockchain Centre Admin
Password: 8080053822
"""
from app import app, db
from models import User, UserProfile
from werkzeug.security import generate_password_hash
import requests
import os
from dotenv import load_dotenv

load_dotenv()

def register_chirag_modi():
    with app.app_context():
        print("=" * 60)
        print("🔐 REGISTERING BLOCKCHAIN CENTRE ADMIN: CHIRAG MODI")
        print("=" * 60)
        
        # User details
        username = "Chirag Modi"
        password = "8080053822"  # Phone number as password
        phone = "918080053822"  # Indian format with country code
        role = "bank"
        
        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        
        if existing_user:
            print(f"\n⚠️  User '{username}' already exists!")
            print(f"   User ID: {existing_user.id}")
            print(f"   Role: {existing_user.role}")
            print(f"   Approved: {existing_user.is_approved}")
            
            # Update password anyway
            existing_user.password = generate_password_hash(password, method='pbkdf2:sha256')
            existing_user.is_approved = True
            db.session.commit()
            print(f"\n✅ Updated password to: {password}")
            user = existing_user
        else:
            # Create new user
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
            
            new_user = User(
                username=username,
                password=hashed_password,
                role=role,
                is_approved=True,  # Auto-approve admin
                coins=0
            )
            db.session.add(new_user)
            db.session.flush()
            
            # Create user profile
            new_profile = UserProfile(
                user_id=new_user.id,
                full_name=username,
                mobile_number=password,
                email=f"{username.lower().replace(' ', '.')}@met.edu",
                department="Blockchain Centre",
                employee_id="ADMIN001"
            )
            db.session.add(new_profile)
            db.session.commit()
            
            print(f"\n✅ Created new user: {username}")
            print(f"   User ID: {new_user.id}")
            print(f"   Role: {role}")
            print(f"   Password: {password}")
            print(f"   Mobile: {phone}")
            user = new_user
        
        # Send WhatsApp notification
        print(f"\n📱 SENDING WHATSAPP NOTIFICATION TO: {phone}")
        print("-" * 60)
        
        api_key = os.getenv('INFOBIP_API_KEY')
        base_url = os.getenv('INFOBIP_BASE_URL')
        whatsapp_number = os.getenv('INFOBIP_WHATSAPP_NUMBER')
        
        if not all([api_key, base_url, whatsapp_number]):
            print("❌ WhatsApp credentials not found in .env file")
            return
        
        url = f"https://{base_url}/whatsapp/1/message/template"
        
        headers = {
            'Authorization': f'App {api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        payload = {
            'messages': [{
                'from': whatsapp_number,
                'to': phone,
                'content': {
                    'templateName': 'campuscoin_approval',
                    'templateData': {
                        'header': {
                            'type': 'IMAGE',
                            'mediaUrl': 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
                        },
                        'body': {
                            'placeholders': [
                                username,  # {{1}} = Name
                                username,  # {{2}} = Username
                                'Blockchain Centre Admin'  # {{3}} = Role
                            ]
                        }
                    },
                    'language': 'en'
                }
            }]
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ WhatsApp notification sent successfully!")
                print(f"   Status: {result.get('messages', [{}])[0].get('status', {}).get('name', 'N/A')}")
                print(f"   Message ID: {result.get('messages', [{}])[0].get('messageId', 'N/A')}")
            else:
                print(f"⚠️  WhatsApp API Error: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"⚠️  WhatsApp notification failed (non-critical): {e}")
        
        # Summary
        print("\n" + "=" * 60)
        print("🎉 REGISTRATION COMPLETE!")
        print("=" * 60)
        print(f"\n📋 LOGIN CREDENTIALS:")
        print(f"   URL: https://campus-coin-kohl.vercel.app/login")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Role: Blockchain Centre (Admin)")
        print(f"   Dashboard: /bank")
        print(f"\n📱 WhatsApp sent to: {phone}")
        print(f"\n🔒 Security Note: Phone number used as password")
        print(f"   Consider changing password after first login!")
        print("=" * 60)

if __name__ == '__main__':
    register_chirag_modi()
