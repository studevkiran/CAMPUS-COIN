#!/usr/bin/env python3
"""
Send WhatsApp Approval Notification to Chirag Modi
Phone: 8080053822
"""
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def send_chirag_whatsapp():
    print("=" * 70)
    print("📱 SENDING WHATSAPP NOTIFICATION TO CHIRAG MODI")
    print("=" * 70)
    
    # User details
    name = "Chirag Modi"
    username = "Chirag Modi"
    role = "Blockchain Centre Admin"
    phone = "918080053822"  # Indian format with country code
    
    # Infobip credentials from .env
    api_key = os.getenv('INFOBIP_API_KEY')
    base_url = os.getenv('INFOBIP_BASE_URL')
    whatsapp_number = os.getenv('INFOBIP_WHATSAPP_NUMBER')
    
    if not all([api_key, base_url, whatsapp_number]):
        print("❌ ERROR: WhatsApp credentials not found in .env file")
        print("\nRequired variables:")
        print("  - INFOBIP_API_KEY")
        print("  - INFOBIP_BASE_URL")
        print("  - INFOBIP_WHATSAPP_NUMBER")
        return False
    
    print(f"\n📋 Message Details:")
    print(f"   Recipient: {name}")
    print(f"   Phone: {phone}")
    print(f"   Role: {role}")
    print(f"   Template: campuscoin_approval")
    print(f"   From: {whatsapp_number}")
    print()
    
    # API endpoint
    url = f"https://{base_url}/whatsapp/1/message/template"
    
    # Headers
    headers = {
        'Authorization': f'App {api_key}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    # Payload with IMAGE header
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
                            name,      # {{1}} = User name
                            username,  # {{2}} = Username
                            role       # {{3}} = User role
                        ]
                    }
                },
                'language': 'en'
            }
        }]
    }
    
    # Send request
    print("🚀 Sending WhatsApp message...")
    print("-" * 70)
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        
        print(f"📊 API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            message_info = result.get('messages', [{}])[0]
            status_info = message_info.get('status', {})
            
            print(f"\n✅ SUCCESS! WhatsApp message sent!")
            print(f"\n📨 Message Details:")
            print(f"   Status: {status_info.get('name', 'N/A')}")
            print(f"   Group: {status_info.get('groupName', 'N/A')}")
            print(f"   Description: {status_info.get('description', 'N/A')}")
            print(f"   Message ID: {message_info.get('messageId', 'N/A')}")
            print(f"   Recipient: {message_info.get('to', 'N/A')}")
            
            print("\n" + "=" * 70)
            print("🎉 NOTIFICATION SENT SUCCESSFULLY!")
            print("=" * 70)
            print(f"\n📱 Chirag Modi should receive:")
            print(f"   ✉️  Account approval notification")
            print(f"   🔐 Login credentials:")
            print(f"      • URL: https://campus-coin-kohl.vercel.app/login")
            print(f"      • Username: {name}")
            print(f"      • Password: 8080053822")
            print(f"      • Role: Blockchain Centre (Admin)")
            print("=" * 70)
            
            return True
            
        else:
            print(f"\n⚠️  API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
            # Try to parse error
            try:
                error_data = response.json()
                if 'requestError' in error_data:
                    error = error_data['requestError']['serviceException']
                    print(f"\nError Code: {error.get('messageId', 'N/A')}")
                    print(f"Error Text: {error.get('text', 'N/A')}")
                    print(f"Variables: {error.get('validationErrors', {})}")
            except:
                pass
            
            return False
            
    except requests.exceptions.Timeout:
        print("❌ ERROR: Request timeout (network issue)")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"❌ ERROR: Connection error - {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == '__main__':
    success = send_chirag_whatsapp()
    exit(0 if success else 1)
