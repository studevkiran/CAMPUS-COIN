"""
Quick test to send WhatsApp message to specific number
"""
import os
import sys

# Set credentials manually if not in environment
# Get these from: https://portal.infobip.com/
if not os.environ.get('INFOBIP_API_KEY'):
    # Check if credentials file exists
    if os.path.exists('.env'):
        from dotenv import load_dotenv
        load_dotenv()
    else:
        print("⚠️  No environment variables found!")
        print("Please set these environment variables:")
        print("  INFOBIP_API_KEY=your_api_key")
        print("  INFOBIP_WHATSAPP_NUMBER=917892045223")
        print("\nOr create a .env file with them.")
        sys.exit(1)

from whatsapp_service import whatsapp_service

# Test user data
test_user = {
    'mobile': '9353469919',
    'name': 'Kiran',
    'username': 'kiran_test',
    'role': 'Student'
}

print("=" * 60)
print("🧪 TESTING WHATSAPP MESSAGE SEND")
print("=" * 60)

# Check if service is enabled
if not whatsapp_service.enabled:
    print("❌ WhatsApp service not enabled!")
    print(f"Provider: {whatsapp_service.provider}")
    print(f"API Key: {'✅ Set' if os.environ.get('INFOBIP_API_KEY') else '❌ Missing'}")
    print(f"WhatsApp Number: {'✅ Set' if os.environ.get('INFOBIP_WHATSAPP_NUMBER') else '❌ Missing'}")
    print("\n💡 Get credentials from: https://portal.infobip.com/")
    print("   Settings → API Keys → Create New")
else:
    print(f"✅ WhatsApp service enabled")
    print(f"Provider: {whatsapp_service.provider}")
    print(f"From: {whatsapp_service.infobip_whatsapp_number}")
    print(f"To: {test_user['mobile']}")
    print("-" * 60)
    
    # Send test message
    print("\n📤 Sending approval notification...")
    result = whatsapp_service.send_approval_confirmation(test_user)
    
    print("\n📊 RESULT:")
    print(result)
    
    if result.get('success'):
        print("\n✅ Message sent successfully!")
        print(f"Check WhatsApp on {test_user['mobile']}")
    else:
        print(f"\n❌ Failed to send message: {result.get('error', result.get('message'))}")

print("=" * 60)
