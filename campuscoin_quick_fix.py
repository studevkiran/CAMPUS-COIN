#!/usr/bin/env python3
"""
Quick WhatsApp Test - Send message to 9353469919
Using CampusCoin Infobip credentials
"""

import requests
import time

# Infobip Credentials
API_KEY = "eac1a42e6e796d2fa5bf2694784cc215-a71a7cc2-09ff-4572-a242-7f992d834242"
BASE_URL = "pek3wv.api.infobip.com"
WHATSAPP_NUMBER = "917892045223"

def send_whatsapp_message(to_number, name, username, role):
    """
    Send WhatsApp message using campuscoin_approval template
    Template ID: 1455740475961471
    """
    url = f"https://{BASE_URL}/whatsapp/1/message/template"
    
    headers = {
        'Authorization': f'App {API_KEY}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    # Format phone number
    phone = str(to_number).strip()
    phone = ''.join(filter(str.isdigit, phone))
    if not phone.startswith('91'):
        phone = '91' + phone
    
    # Using campuscoin_approval template
    # Template has IMAGE header - must include header data
    payload = {
        'messages': [{
            'from': WHATSAPP_NUMBER,
            'to': phone,
            'messageId': f'campuscoin-test-{int(time.time())}',
            'content': {
                'templateName': 'campuscoin_approval',
                'templateData': {
                    'header': {
                        'type': 'IMAGE',
                        'mediaUrl': 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
                    },
                    'body': {
                        'placeholders': [name, username, role]
                    }
                },
                'language': 'en'
            }
        }]
    }
    
    print("=" * 60)
    print("📱 SENDING WHATSAPP MESSAGE")
    print("=" * 60)
    print(f"From: {WHATSAPP_NUMBER}")
    print(f"To: {phone}")
    print(f"Template: campuscoin_approval")
    print(f"Name: {name}")
    print(f"Username: {username}")
    print(f"Role: {role}")
    print("-" * 60)
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        result = response.json()
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {result}")
        print("-" * 60)
        
        if response.ok:
            print("✅ MESSAGE SENT SUCCESSFULLY!")
            print(f"📱 Check WhatsApp on {to_number}")
            return True
        else:
            print("❌ FAILED TO SEND MESSAGE")
            error_msg = result.get('requestError', {}).get('serviceException', {}).get('text', 'Unknown error')
            print(f"Error: {error_msg}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False
    finally:
        print("=" * 60)

if __name__ == '__main__':
    # Send test message to 9353469919
    send_whatsapp_message(
        to_number='9353469919',
        name='Kiran',
        username='kiran_test',
        role='Student'
    )
