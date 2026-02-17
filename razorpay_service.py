"""
Razorpay Payment Gateway Integration
Supports both Test and Production modes
"""

import razorpay
import os
from datetime import datetime
import hmac
import hashlib

class RazorpayService:
    def __init__(self, mode=None):
        """Initialize Razorpay client based on environment or specified mode"""
        # Allow mode override, otherwise use environment variable
        if mode:
            self.mode = mode
        else:
            self.mode = os.environ.get('RAZORPAY_MODE', 'test')  # 'test' or 'live'
        
        if self.mode == 'live':
            # Production keys
            self.key_id = os.environ.get('RAZORPAY_KEY_ID_LIVE')
            self.key_secret = os.environ.get('RAZORPAY_KEY_SECRET_LIVE')
        else:
            # Test keys
            self.key_id = os.environ.get('RAZORPAY_KEY_ID_TEST', 'rzp_test_xxxxxxxxxx')
            self.key_secret = os.environ.get('RAZORPAY_KEY_SECRET_TEST', 'your_test_secret')
        
        if not self.key_id or not self.key_secret or 'xxxx' in self.key_id:
            raise ValueError(f"Razorpay {self.mode} credentials not configured")
        
        self.client = razorpay.Client(auth=(self.key_id, self.key_secret))
        self.currency = 'INR'
    
    def create_order(self, amount, receipt_id=None, notes=None):
        """
        Create a Razorpay order
        
        Args:
            amount (int): Amount in rupees (will be converted to paise)
            receipt_id (str): Unique receipt ID for your reference
            notes (dict): Additional notes/metadata
        
        Returns:
            dict: Order details from Razorpay
        """
        try:
            # Convert rupees to paise (Razorpay uses smallest currency unit)
            amount_in_paise = int(amount * 100)
            
            if not receipt_id:
                receipt_id = f"receipt_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            order_data = {
                'amount': amount_in_paise,
                'currency': self.currency,
                'receipt': receipt_id,
                'payment_capture': 1  # Auto capture payment
            }
            
            if notes:
                order_data['notes'] = notes
            
            order = self.client.order.create(data=order_data)
            return {
                'success': True,
                'order_id': order['id'],
                'amount': amount,
                'currency': self.currency,
                'key_id': self.key_id,
                'mode': self.mode
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_payment_signature(self, razorpay_order_id, razorpay_payment_id, razorpay_signature):
        """
        Verify payment signature to ensure authenticity
        
        Args:
            razorpay_order_id (str): Order ID from Razorpay
            razorpay_payment_id (str): Payment ID from Razorpay
            razorpay_signature (str): Signature from Razorpay
        
        Returns:
            bool: True if signature is valid, False otherwise
        """
        try:
            # Create the expected signature
            message = f"{razorpay_order_id}|{razorpay_payment_id}"
            expected_signature = hmac.new(
                self.key_secret.encode('utf-8'),
                message.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(expected_signature, razorpay_signature)
        
        except Exception as e:
            print(f"Signature verification error: {e}")
            return False
    
    def fetch_payment(self, payment_id):
        """
        Fetch payment details from Razorpay
        
        Args:
            payment_id (str): Razorpay payment ID
        
        Returns:
            dict: Payment details
        """
        try:
            payment = self.client.payment.fetch(payment_id)
            return {
                'success': True,
                'payment': payment
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def refund_payment(self, payment_id, amount=None, notes=None):
        """
        Refund a payment (full or partial)
        
        Args:
            payment_id (str): Razorpay payment ID
            amount (int): Amount to refund in rupees (None for full refund)
            notes (dict): Additional notes
        
        Returns:
            dict: Refund details
        """
        try:
            refund_data = {}
            
            if amount:
                refund_data['amount'] = int(amount * 100)  # Convert to paise
            
            if notes:
                refund_data['notes'] = notes
            
            refund = self.client.payment.refund(payment_id, refund_data)
            return {
                'success': True,
                'refund': refund
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_mode(self):
        """Return current mode (test or live)"""
        return self.mode
    
    def is_test_mode(self):
        """Check if running in test mode"""
        return self.mode == 'test'
