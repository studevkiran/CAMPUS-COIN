"""
WhatsApp Notification Service for CampusCoin
Supports Infobip (global) and Gupshup (India) providers
"""

import os
import time
import requests
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter to prevent API frequency capping (max 30 messages/min)"""
    
    def __init__(self, min_delay=2.0):
        self.last_sent_time = 0
        self.min_delay = min_delay  # 2 seconds between messages
    
    def wait(self):
        """Wait if necessary to respect rate limits"""
        now = time.time()
        time_since_last = now - self.last_sent_time
        
        if time_since_last < self.min_delay:
            wait_time = self.min_delay - time_since_last
            logger.info(f"⏳ Rate limiting: waiting {wait_time:.2f}s before sending...")
            time.sleep(wait_time)
        
        self.last_sent_time = time.time()


class WhatsAppService:
    """Universal WhatsApp service supporting multiple providers"""
    
    def __init__(self):
        self.provider = os.environ.get('WHATSAPP_PROVIDER', 'infobip')
        self.enabled = self._check_enabled()
        self.rate_limiter = RateLimiter()
        
        # Provider-specific config
        if self.provider == 'infobip':
            self.infobip_api_key = os.environ.get('INFOBIP_API_KEY')
            self.infobip_base_url = os.environ.get('INFOBIP_BASE_URL', 'api.infobip.com')
            self.infobip_whatsapp_number = os.environ.get('INFOBIP_WHATSAPP_NUMBER')
            self.infobip_template = os.environ.get('INFOBIP_TEMPLATE_NAME', 'campuscoin_notification')
        elif self.provider == 'gupshup':
            self.gupshup_api_key = os.environ.get('GUPSHUP_API_KEY')
            self.gupshup_app_name = os.environ.get('GUPSHUP_APP_NAME')
            self.gupshup_template_id = os.environ.get('GUPSHUP_TEMPLATE_ID')
        
        self.base_url = os.environ.get('BASE_URL', 'https://campus-coin-kohl.vercel.app')
    
    def _check_enabled(self):
        """Check if WhatsApp is properly configured"""
        if self.provider == 'infobip':
            return bool(
                os.environ.get('INFOBIP_API_KEY') and 
                os.environ.get('INFOBIP_WHATSAPP_NUMBER')
            )
        elif self.provider == 'gupshup':
            return bool(
                os.environ.get('GUPSHUP_API_KEY') and 
                os.environ.get('GUPSHUP_APP_NAME')
            )
        return False
    
    def format_phone_number(self, mobile):
        """Format phone number with country code (default India +91)"""
        phone = str(mobile).strip()
        # Remove all non-digit characters
        phone = ''.join(filter(str.isdigit, phone))
        
        # Add country code if missing
        if not phone.startswith('91'):
            phone = '91' + phone
        
        return phone
    
    def send_approval_confirmation(self, user_data):
        """Send WhatsApp when user account is approved"""
        if not self.enabled:
            logger.warning("⚠️ WhatsApp not configured - skipping notification")
            return {'success': False, 'message': 'WhatsApp not configured'}
        
        try:
            phone = self.format_phone_number(user_data.get('mobile'))
            name = user_data.get('name')
            username = user_data.get('username')
            role = user_data.get('role', 'User')
            
            message = f"""✅ *ACCOUNT APPROVED*

Hi {name}, 👋

Your CampusCoin account has been approved by the Blockchain Centre!

📋 *Account Details:*
👤 Name: {name}
🆔 Username: {username}
👔 Role: {role.title()}

🔗 Login now: {self.base_url}/login

Welcome to CampusCoin MET! 🪙"""
            
            return self._send_message(phone, name, message, 'approval')
            
        except Exception as e:
            logger.error(f"❌ Error sending approval confirmation: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def send_payment_confirmation(self, transaction_data):
        """Send WhatsApp when student receives MET tokens"""
        if not self.enabled:
            logger.warning("⚠️ WhatsApp not configured - skipping notification")
            return {'success': False, 'message': 'WhatsApp not configured'}
        
        try:
            phone = self.format_phone_number(transaction_data.get('mobile'))
            name = transaction_data.get('name')
            amount = transaction_data.get('amount', 0)
            from_user = transaction_data.get('from_user', 'Blockchain Centre')
            new_balance = transaction_data.get('new_balance', 0)
            transaction_id = transaction_data.get('transaction_id', 'N/A')
            
            message = f"""💰 *PAYMENT RECEIVED*

Hi {name}, 👋

You have received MET tokens!

📋 *Transaction Details:*
💵 Amount: {amount} MET
👤 From: {from_user}
🆔 Transaction ID: {transaction_id}
💼 New Balance: {new_balance} MET

🔗 View dashboard: {self.base_url}/dashboard

Thank you for using CampusCoin MET! 🪙"""
            
            return self._send_message(phone, name, message, 'payment')
            
        except Exception as e:
            logger.error(f"❌ Error sending payment confirmation: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def send_merchant_payment_notification(self, payment_data):
        """Send WhatsApp when merchant receives payment"""
        if not self.enabled:
            logger.warning("⚠️ WhatsApp not configured - skipping notification")
            return {'success': False, 'message': 'WhatsApp not configured'}
        
        try:
            phone = self.format_phone_number(payment_data.get('mobile'))
            merchant_name = payment_data.get('merchant_name')
            amount = payment_data.get('amount', 0)
            customer_name = payment_data.get('customer_name', 'Student')
            new_balance = payment_data.get('new_balance', 0)
            transaction_id = payment_data.get('transaction_id', 'N/A')
            
            message = f"""🛒 *PAYMENT RECEIVED*

Hi {merchant_name}, 👋

You have received a payment in MET tokens!

📋 *Transaction Details:*
💵 Amount: {amount} MET
👤 From: {customer_name}
🆔 Transaction ID: {transaction_id}
💼 New Balance: {new_balance} MET

🔗 View dashboard: {self.base_url}/merchant-dashboard

Thank you for accepting CampusCoin MET! 🪙"""
            
            return self._send_message(phone, merchant_name, message, 'merchant_payment')
            
        except Exception as e:
            logger.error(f"❌ Error sending merchant payment notification: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def send_lecturer_reward_notification(self, reward_data):
        """Send WhatsApp when lecturer reward is approved"""
        if not self.enabled:
            logger.warning("⚠️ WhatsApp not configured - skipping notification")
            return {'success': False, 'message': 'WhatsApp not configured'}
        
        try:
            phone = self.format_phone_number(reward_data.get('mobile'))
            name = reward_data.get('name')
            amount = reward_data.get('amount', 0)
            reason = reward_data.get('reason', 'Outstanding work')
            new_balance = reward_data.get('new_balance', 0)
            
            message = f"""🎉 *REWARD APPROVED*

Hi {name}, 👋

Your reward request has been approved!

📋 *Reward Details:*
💵 Amount: {amount} MET
📝 Reason: {reason}
💼 New Balance: {new_balance} MET

🔗 View dashboard: {self.base_url}/lecturer-dashboard

Congratulations! 🎊"""
            
            return self._send_message(phone, name, message, 'reward')
            
        except Exception as e:
            logger.error(f"❌ Error sending reward notification: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _send_message(self, phone, name, message, message_type):
        """Internal method to send message via configured provider"""
        logger.info(f"📱 Sending {message_type} WhatsApp to {phone}")
        
        # Apply rate limiting
        self.rate_limiter.wait()
        
        if self.provider == 'infobip':
            return self._send_via_infobip(phone, name, message, message_type)
        elif self.provider == 'gupshup':
            return self._send_via_gupshup(phone, name, message, message_type)
        else:
            return {'success': False, 'error': 'Unknown provider'}
    
    def _send_via_infobip(self, phone, name, message, message_type):
        """Send via Infobip API with retry logic"""
        url = f"https://{self.infobip_base_url}/whatsapp/1/message/text"
        
        headers = {
            'Authorization': f'App {self.infobip_api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        payload = {
            'from': self.infobip_whatsapp_number,
            'to': phone,
            'messageId': f'campuscoin-{message_type}-{int(time.time())}',
            'content': {
                'text': message
            }
        }
        
        # Retry logic with exponential backoff
        max_retries = 3
        
        for attempt in range(1, max_retries + 1):
            try:
                response = requests.post(url, json=payload, headers=headers, timeout=10)
                result = response.json()
                
                logger.info(f"📥 Infobip Response Status: {response.status_code}")
                
                # Check for rate limit error
                if response.status_code == 429:
                    logger.warning(f"⏳ Rate limited. Waiting before retry {attempt}/{max_retries}...")
                    time.sleep(5)
                    continue
                
                if not response.ok:
                    error_msg = result.get('requestError', {}).get('serviceException', {}).get('text', 'Unknown error')
                    raise Exception(f"Infobip API error: {error_msg}")
                
                logger.info("✅ WhatsApp sent successfully via Infobip")
                return {
                    'success': True,
                    'provider': 'infobip',
                    'to': phone,
                    'message_type': message_type,
                    'response': result
                }
                
            except Exception as e:
                logger.error(f"❌ Attempt {attempt} failed: {str(e)}")
                
                if attempt == max_retries:
                    return {'success': False, 'error': str(e)}
                
                # Exponential backoff: 2s, 4s, 8s
                time.sleep(2 ** attempt)
        
        return {'success': False, 'error': 'Max retries exceeded'}
    
    def _send_via_gupshup(self, phone, name, message, message_type):
        """Send via Gupshup API"""
        url = 'https://api.gupshup.io/sm/api/v1/msg'
        
        headers = {
            'apikey': self.gupshup_api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        payload = {
            'channel': 'whatsapp',
            'source': self.gupshup_app_name,
            'destination': phone,
            'message': message,
            'src.name': self.gupshup_app_name
        }
        
        try:
            response = requests.post(url, data=payload, headers=headers, timeout=10)
            result = response.json()
            
            logger.info(f"📊 Gupshup Response: {result}")
            
            if not response.ok or result.get('status') == 'error':
                raise Exception(result.get('message', 'Gupshup API error'))
            
            logger.info("✅ WhatsApp sent successfully via Gupshup")
            return {
                'success': True,
                'provider': 'gupshup',
                'to': phone,
                'message_type': message_type,
                'message_id': result.get('messageId'),
                'response': result
            }
            
        except Exception as e:
            logger.error(f"❌ Gupshup error: {str(e)}")
            return {'success': False, 'error': str(e)}


# Create singleton instance
whatsapp_service = WhatsAppService()
