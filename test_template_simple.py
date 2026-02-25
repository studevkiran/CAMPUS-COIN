#!/usr/bin/env python3
"""
WhatsApp Template Test with IMAGE Header
Testing campuscoin_approval template with proper header data
"""

import requests
import time

# Infobip Credentials
API_KEY = "eac1a42e6e796d2fa5bf2694784cc215-a71a7cc2-09ff-4572-a242-7f992d834242"
BASE_URL = "pek3wv.api.infobip.com"
WHATSAPP_NUMBER = "917892045223"

def send_test_message():
    """Send template message with IMAGE header"""
    url = f"https://{BASE_URL}/whatsapp/1/message/template"
    
    headers = {
        'Authorization': f'App {API_KEY}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    # Payload with IMAGE header + body variables
    payload = {
        'messages': [{
            'from': WHATSAPP_NUMBER,
            'to': '919353469919',
            'content': {
                'templateName': 'campuscoin_approval',
                'templateData': {
                    'header': {
                        'type': 'IMAGE',
                        'mediaUrl': 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
                    },
                    'body': {
                        'placeholders': ['Kiran', 'kiran_test', 'Student']
                    }
                },
                'language': 'en'
            }
        }]
    }
    
    print("=" * 60)
    print("📱 TEMPLATE TEST WITH IMAGE HEADER")
    print("=" * 60)
    print("Template: campuscoin_approval")
    print("Header: IMAGE")
    print("Variables: Kiran, kiran_test, Student")
    print("-" * 60)
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        result = response.json()
        
        print(f"Status: {response.status_code}")
        print(f"Response: {result}")
        print("-" * 60)
        
        if response.ok:
            print("✅ SUCCESS!")
            print("Template with IMAGE header working!")
        else:
            print("❌ FAILED")
            error = result.get('requestError', {}).get('serviceException', {})
            print(f"Error: {error.get('text', 'Unknown')}")
            print(f"Code: {error.get('messageId', 'N/A')}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    finally:
        print("=" * 60)

if __name__ == '__main__':
    send_test_message()
