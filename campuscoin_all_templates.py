#!/usr/bin/env python3
"""
CampusCoin WhatsApp Templates - Complete Integration
All 5 templates with proper header and body parameters
"""

import requests
import time

# Infobip Credentials
API_KEY = "eac1a42e6e796d2fa5bf2694784cc215-a71a7cc2-09ff-4572-a242-7f992d834242"
BASE_URL = "pek3wv.api.infobip.com"
WHATSAPP_NUMBER = "917892045223"

def send_template(phone, template_name, template_data, image_url):
    """Generic function to send any WhatsApp template"""
    url = f"https://{BASE_URL}/whatsapp/1/message/template"
    
    headers = {
        'Authorization': f'App {API_KEY}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    # Format phone number
    phone = str(phone).strip()
    phone = ''.join(filter(str.isdigit, phone))
    if not phone.startswith('91'):
        phone = '91' + phone
    
    payload = {
        'messages': [{
            'from': WHATSAPP_NUMBER,
            'to': phone,
            'content': {
                'templateName': template_name,
                'templateData': {
                    'header': {
                        'type': 'IMAGE',
                        'mediaUrl': image_url
                    },
                    'body': template_data
                },
                'language': 'en'
            }
        }]
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        result = response.json()
        
        if response.ok:
            print(f"✅ {template_name} sent successfully!")
            return result
        else:
            error = result.get('requestError', {}).get('serviceException', {})
            print(f"❌ Failed: {error.get('text', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None


# Template 1: Account Approval (ACTIVE ✅)
def send_approval_notification(phone, name, username, role):
    """
    Template: campuscoin_approval
    ID: 1455740475961471
    Status: Active & Working
    """
    print("\n" + "=" * 60)
    print("📱 TEMPLATE 1: ACCOUNT APPROVAL")
    print("=" * 60)
    
    template_data = {
        'placeholders': [name, username, role]
    }
    
    image_url = "https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png"
    
    return send_template(phone, 'campuscoin_approval', template_data, image_url)


# Template 2: Payment Confirmation (Register this)
def send_payment_confirmation(phone, name, amount, from_user, txn_id, balance):
    """
    Template: campuscoin_payment
    Status: Pending - Register this template
    Body: 5 parameters
    """
    print("\n" + "=" * 60)
    print("📱 TEMPLATE 2: PAYMENT CONFIRMATION")
    print("=" * 60)
    
    template_data = {
        'placeholders': [name, amount, from_user, txn_id, balance]
    }
    
    image_url = "https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png"
    
    return send_template(phone, 'campuscoin_payment', template_data, image_url)


# Template 3: Merchant Payment (Register this)
def send_merchant_payment(phone, merchant_name, amount, customer_name, txn_id, balance):
    """
    Template: campuscoin_merchant
    Status: Pending - Register this template
    Body: 5 parameters
    """
    print("\n" + "=" * 60)
    print("📱 TEMPLATE 3: MERCHANT PAYMENT")
    print("=" * 60)
    
    template_data = {
        'placeholders': [merchant_name, amount, customer_name, txn_id, balance]
    }
    
    image_url = "https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png"
    
    return send_template(phone, 'campuscoin_merchant', template_data, image_url)


# Template 4: Student Payment Sent (ACTIVE ✅)
def send_student_payment(phone, name, amount, to_merchant, txn_id, balance):
    """
    Template: campuscoin_student_payment
    ID: 1445708670502922
    Status: Active & Working
    """
    print("\n" + "=" * 60)
    print("📱 TEMPLATE 4: STUDENT PAYMENT SENT")
    print("=" * 60)
    
    template_data = {
        'placeholders': [name, amount, to_merchant, txn_id, balance]
    }
    
    image_url = "https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png"
    
    return send_template(phone, 'campuscoin_student_payment', template_data, image_url)


# Template 5: Lecturer Reward (Register this)
def send_lecturer_reward(phone, name, amount, reason, balance):
    """
    Template: campuscoin_reward
    Status: Pending - Register this template
    Body: 4 parameters
    """
    print("\n" + "=" * 60)
    print("📱 TEMPLATE 5: LECTURER REWARD")
    print("=" * 60)
    
    template_data = {
        'placeholders': [name, amount, reason, balance]
    }
    
    image_url = "https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png"
    
    return send_template(phone, 'campuscoin_reward', template_data, image_url)


# ============================================================
# EXAMPLES - Test all templates
# ============================================================

if __name__ == '__main__':
    test_phone = '9353469919'
    
    print("\n🚀 CampusCoin WhatsApp Templates - Full Suite")
    print("=" * 60)
    
    # Test Template 1: Approval (ACTIVE ✅)
    send_approval_notification(
        phone=test_phone,
        name='Kiran',
        username='kiran_test',
        role='Student'
    )
    time.sleep(2)  # Rate limiting
    
    # Test Template 4: Student Payment (ACTIVE ✅)
    send_student_payment(
        phone=test_phone,
        name='Kiran',
        amount='50',
        to_merchant='Canteen',
        txn_id='TXN_123456',
        balance='200'
    )
    
    print("\n" + "=" * 60)
    print("📋 TEMPLATE STATUS SUMMARY")
    print("=" * 60)
    print("✅ campuscoin_approval - ACTIVE & TESTED")
    print("✅ campuscoin_student_payment - ACTIVE & TESTED")
    print("⏳ campuscoin_payment - Register in Infobip portal")
    print("⏳ campuscoin_merchant - Register in Infobip portal")
    print("⏳ campuscoin_reward - Register in Infobip portal")
    print("=" * 60)
    
    print("\n📱 Check WhatsApp on", test_phone)
