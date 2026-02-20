#!/usr/bin/env python3
"""
Quick WhatsApp Testing Script for CampusCoin
Tests WhatsApp notifications using SNEHA-SAURABHA credentials
"""

import os
from dotenv import load_dotenv

# Load test environment variables
load_dotenv('.env.whatsapp.test')

# Import WhatsApp service
from whatsapp_service import whatsapp_service

def test_approval_notification():
    """Test account approval notification"""
    print("\n📱 Testing Account Approval Notification...")
    print(f"Sending to: {os.getenv('TEST_MOBILE')}")
    
    result = whatsapp_service.send_approval_confirmation({
        'name': 'Kiran (Test User)',
        'username': 'kiran_test',
        'mobile': os.getenv('TEST_MOBILE'),
        'role': 'student'
    })
    
    print(f"Result: {result}")
    return result

def test_payment_notification():
    """Test payment confirmation notification"""
    print("\n💰 Testing Payment Confirmation...")
    print(f"Sending to: {os.getenv('TEST_MOBILE')}")
    
    result = whatsapp_service.send_payment_confirmation({
        'name': 'Kiran (Test User)',
        'mobile': os.getenv('TEST_MOBILE'),
        'amount': 100,
        'from_user': 'Razorpay Test Purchase',
        'new_balance': 250,
        'transaction_id': 'TEST_TXN_123456'
    })
    
    print(f"Result: {result}")
    return result

def test_merchant_notification():
    """Test merchant payment notification"""
    print("\n🛒 Testing Merchant Payment Notification...")
    print(f"Sending to: {os.getenv('TEST_MOBILE')}")
    
    result = whatsapp_service.send_merchant_payment_notification({
        'merchant_name': 'Library (Test)',
        'mobile': os.getenv('TEST_MOBILE'),
        'amount': 50,
        'customer_name': 'Student Test',
        'new_balance': 300,
        'transaction_id': 'TEST_MERCHANT_789'
    })
    
    print(f"Result: {result}")
    return result

def test_lecturer_reward():
    """Test lecturer reward notification"""
    print("\n🎉 Testing Lecturer Reward Notification...")
    print(f"Sending to: {os.getenv('TEST_MOBILE')}")
    
    result = whatsapp_service.send_lecturer_reward_notification({
        'name': 'Kiran (Test Student)',
        'mobile': os.getenv('TEST_MOBILE'),
        'amount': 75,
        'reason': 'Outstanding project work',
        'new_balance': 175
    })
    
    print(f"Result: {result}")
    return result

def main():
    """Run all tests"""
    print("="*60)
    print("🧪 CampusCoin WhatsApp Notification Tests")
    print("="*60)
    
    if not whatsapp_service.enabled:
        print("\n❌ WhatsApp not configured!")
        print("Please check .env.whatsapp.test file")
        return
    
    print(f"\n✅ WhatsApp Provider: {whatsapp_service.provider}")
    print(f"✅ Base URL: {os.getenv('INFOBIP_BASE_URL')}")
    print(f"✅ Template: {os.getenv('INFOBIP_TEMPLATE_NAME')}")
    print(f"✅ Test Mobile: {os.getenv('TEST_MOBILE')}")
    
    print("\n" + "="*60)
    print("Starting Tests (2 second delay between messages)")
    print("="*60)
    
    # Test all notification types
    tests = [
        ('Account Approval', test_approval_notification),
        ('Payment Confirmation', test_payment_notification),
        ('Merchant Payment', test_merchant_notification),
        ('Lecturer Reward', test_lecturer_reward)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result.get('success', False)))
        except Exception as e:
            print(f"\n❌ Error in {name}: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, s in results if s)
    total = len(results)
    print(f"\n{passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! Check WhatsApp on 9353469919")
    else:
        print("\n⚠️ Some tests failed. Check error messages above.")

if __name__ == '__main__':
    main()
