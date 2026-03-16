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
            base_url = (os.environ.get('INFOBIP_BASE_URL', 'api.infobip.com') or '').strip()
            self.infobip_base_url = base_url.replace('https://', '').replace('http://', '').rstrip('/')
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

        # Remove leading zero prefixes (e.g., 098xxxx)
        phone = phone.lstrip('0')

        # If a full international-style number already exists, keep last 12 digits for India format
        if len(phone) > 12:
            phone = phone[-12:]

        # Convert local 10-digit India number to 91-prefixed format
        if len(phone) == 10:
            phone = '91' + phone
        
        # Add country code if missing
        if not phone.startswith('91'):
            phone = '91' + phone

        # Keep only standard India E.164-like length without plus (12 digits)
        if len(phone) > 12:
            phone = phone[-12:]
        
        return phone
    
    def send_approval_confirmation(self, user_data):
        """Send WhatsApp when user account is approved"""
        if not self.enabled:
            logger.warning("⚠️ WhatsApp not configured - skipping notification")
            return {'success': False, 'message': 'WhatsApp not configured'}
        
        try:
            phone = self.format_phone_number(user_data.get('mobile'))
            name = user_data.get('name')
            
            # Pass full user_data to template method
            return self._send_message_template(phone, user_data, 'approval')
            
        except Exception as e:
            logger.error(f"❌ Error sending approval confirmation: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _send_message_template(self, phone, user_data, message_type):
        """Internal method to send template message via configured provider"""
        logger.info(f"📱 Sending {message_type} WhatsApp template to {phone}")
        
        # Apply rate limiting
        self.rate_limiter.wait()
        
        if self.provider == 'infobip':
            primary = self._send_template_infobip(phone, user_data, message_type)
            if primary.get('success'):
                return primary

            # Fallback to text API when template fails (e.g., unapproved template / payload mismatch)
            fallback_text = self._build_fallback_text(user_data, message_type)
            logger.warning(f"⚠️ Template send failed, trying Infobip text fallback for {message_type}")
            return self._send_via_infobip_text(phone, fallback_text, message_type)

        if self.provider == 'gupshup':
            # Gupshup path uses plain text reliably across transaction/approval events.
            fallback_text = self._build_fallback_text(user_data, message_type)
            return self._send_via_gupshup(phone, user_data.get('name', 'User'), fallback_text, message_type)

        return {'success': False, 'error': f'Unsupported WhatsApp provider: {self.provider}'}

    def _build_fallback_text(self, user_data, message_type):
        """Build plain-text message fallback for providers/template failures."""
        if message_type == 'approval':
            return (
                f"CampusCoin Account Approved\n"
                f"Name: {user_data.get('name', 'User')}\n"
                f"Username: {user_data.get('username', 'N/A')}\n"
                f"Role: {user_data.get('role', 'User')}\n"
                f"Login: {self.base_url}/login"
            )

        if message_type == 'payment':
            return (
                f"CampusCoin Transaction Alert\n"
                f"Hi {user_data.get('name', 'User')}, you sent {user_data.get('amount', 0)} MET\n"
                f"To: {user_data.get('from_user', 'N/A')}\n"
                f"Txn: {user_data.get('transaction_id', 'N/A')}\n"
                f"Balance: {user_data.get('new_balance', 0)} MET"
            )

        if message_type == 'merchant_payment':
            return (
                f"CampusCoin Merchant Payment\n"
                f"Hi {user_data.get('merchant_name', 'Merchant')}, you received {user_data.get('amount', 0)} MET\n"
                f"From: {user_data.get('customer_name', 'N/A')}\n"
                f"Txn: {user_data.get('transaction_id', 'N/A')}\n"
                f"Balance: {user_data.get('new_balance', 0)} MET"
            )

        if message_type == 'reward':
            return (
                f"CampusCoin Reward Approved\n"
                f"Hi {user_data.get('name', 'User')}, reward credited: {user_data.get('amount', 0)} MET\n"
                f"Reason: {user_data.get('reason', 'N/A')}\n"
                f"Balance: {user_data.get('new_balance', 0)} MET"
            )

        return f"CampusCoin notification: {message_type}"
    
    def send_payment_confirmation(self, transaction_data):
        """Send WhatsApp when student receives MET tokens"""
        if not self.enabled:
            logger.warning("⚠️ WhatsApp not configured - skipping notification")
            return {'success': False, 'message': 'WhatsApp not configured'}
        
        try:
            phone = self.format_phone_number(transaction_data.get('mobile'))
            
            # Use template API
            return self._send_message_template(phone, transaction_data, 'payment')
            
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
            
            # Use template API
            return self._send_message_template(phone, payment_data, 'merchant_payment')
            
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
            
            # Use template API
            return self._send_message_template(phone, reward_data, 'reward')
            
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
        """Send via Infobip API with retry logic - Using TEMPLATE messages"""
        
        # Use template API for approved templates
        if message_type == 'approval':
            return self._send_template_infobip(phone, name, message_type)
        
        # Fallback to text API for other message types (requires session)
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

    def _send_via_infobip_text(self, phone, message, message_type):
        """Send via Infobip text endpoint with retry logic."""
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

        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                response = requests.post(url, json=payload, headers=headers, timeout=10)
                result = response.json()

                if response.status_code == 429:
                    time.sleep(5)
                    continue

                if not response.ok:
                    error_msg = result.get('requestError', {}).get('serviceException', {}).get('text', 'Unknown error')
                    raise Exception(f"Infobip text API error: {error_msg}")

                return {
                    'success': True,
                    'provider': 'infobip',
                    'to': phone,
                    'message_type': message_type,
                    'response': result
                }
            except Exception as e:
                logger.error(f"❌ Infobip text attempt {attempt} failed: {str(e)}")
                if attempt == max_retries:
                    return {'success': False, 'error': str(e)}
                time.sleep(2 ** attempt)

        return {'success': False, 'error': 'Max retries exceeded'}
    
    def _send_template_infobip(self, phone, user_data, message_type):
        """Send via Infobip Template API (for approved templates)"""
        url = f"https://{self.infobip_base_url}/whatsapp/1/message/template"
        
        headers = {
            'Authorization': f'App {self.infobip_api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Extract data based on message type
        if message_type == 'approval':
            name = user_data.get('name', 'User')
            username = user_data.get('username', 'N/A')
            role = user_data.get('role', 'User')
            
            template_name = 'campuscoin_approval'
            placeholders = [name, username, role]
            image_url = 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
            
        elif message_type == 'payment':
            name = user_data.get('name', 'User')
            amount = str(user_data.get('amount', 0))
            from_user = user_data.get('from_user', 'System')
            txn_id = user_data.get('transaction_id', 'N/A')
            balance = str(user_data.get('new_balance', 0))
            
            template_name = 'campuscoin_student_payment'  # Using approved template name
            placeholders = [name, amount, from_user, txn_id, balance]
            image_url = 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png'
            
        elif message_type == 'merchant_payment':
            merchant_name = user_data.get('merchant_name', 'Merchant')
            amount = str(user_data.get('amount', 0))
            customer_name = user_data.get('customer_name', 'Student')
            txn_id = user_data.get('transaction_id', 'N/A')
            balance = str(user_data.get('new_balance', 0))
            
            template_name = 'campuscoin_merchant'
            placeholders = [merchant_name, amount, customer_name, txn_id, balance]
            image_url = 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png'
            
        elif message_type == 'reward':
            name = user_data.get('name', 'User')
            amount = str(user_data.get('amount', 0))
            reason = user_data.get('reason', 'Outstanding work')
            balance = str(user_data.get('new_balance', 0))
            
            template_name = 'campuscoin_reward'
            placeholders = [name, amount, reason, balance]
            image_url = 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
            
        else:
            return {'success': False, 'error': f'Template not configured for message type: {message_type}'}
        
        # Build template data with IMAGE header
        template_data = {
            'header': {
                'type': 'IMAGE',
                'mediaUrl': image_url
            },
            'body': {
                'placeholders': placeholders
            }
        }
        
        payload = {
            'messages': [{
                'from': self.infobip_whatsapp_number,
                'to': phone,
                'content': {
                    'templateName': template_name,
                    'templateData': template_data,
                    'language': 'en'
                }
            }]
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            result = response.json()
            
            logger.info(f"📥 Infobip Template Response Status: {response.status_code}")
            
            if not response.ok:
                error_msg = result.get('requestError', {}).get('serviceException', {}).get('text', 'Unknown error')
                raise Exception(f"Infobip Template API error: {error_msg}")
            
            logger.info(f"✅ WhatsApp template '{template_name}' sent successfully via Infobip")
            return {
                'success': True,
                'provider': 'infobip',
                'to': phone,
                'message_type': message_type,
                'template': template_name,
                'response': result
            }
            
        except Exception as e:
            logger.error(f"❌ Template send failed: {str(e)}")
            return {'success': False, 'error': str(e)}
    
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
