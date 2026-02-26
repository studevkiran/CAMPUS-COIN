"""
Payment Routes for Razorpay Integration
Handles coin purchases via Razorpay gateway
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Payment, AuditLog, UserProfile
from razorpay_service import RazorpayService
from blockchain import Blockchain
from whatsapp_service import whatsapp_service
from datetime import datetime
import hmac
import hashlib

payment = Blueprint('payment', __name__)

# Blockchain instance (will be loaded from DB within request context)
_blockchain = Blockchain(db=db)

def get_blockchain():
    """Get blockchain instance and ensure it's loaded from database"""
    _blockchain.ensure_loaded()
    return _blockchain

# Coin packages (amount in INR → coins)
COIN_PACKAGES = {
    'starter': {'amount': 100, 'coins': 100, 'name': 'Starter Pack'},
    'basic': {'amount': 500, 'coins': 550, 'name': 'Basic Pack', 'bonus': 50},
    'premium': {'amount': 1000, 'coins': 1200, 'name': 'Premium Pack', 'bonus': 200},
    'mega': {'amount': 2000, 'coins': 2500, 'name': 'Mega Pack', 'bonus': 500},
}

@payment.route('/buy-coins')
@login_required
def buy_coins():
    """Display coin purchase page"""
    return render_template('buy_coins.html')

@payment.route('/create-order', methods=['POST'])
@login_required
def create_order():
    """Create a Razorpay order for coin purchase"""
    try:
        data = request.get_json()
        package_id = data.get('package')
        custom_amount = data.get('amount')  # NEW: Support custom amounts
        requested_mode = data.get('mode', 'test')  # Get mode from frontend
        
        # Validate mode
        if requested_mode not in ['test', 'live']:
            return jsonify({'success': False, 'error': 'Invalid payment mode'}), 400
        
        # Initialize Razorpay service with requested mode
        try:
            razorpay_service_instance = RazorpayService(mode=requested_mode)
        except ValueError as e:
            return jsonify({'success': False, 'error': f'{requested_mode.title()} mode not configured: {str(e)}'}), 500
        
        # NEW: Handle custom amount or package
        if custom_amount:
            # Custom amount purchase (1:1 ratio)
            amount = int(custom_amount)
            if amount < 1 or amount > 100000:
                return jsonify({'success': False, 'error': 'Amount must be between ₹1 and ₹100,000'}), 400
            coins = amount  # 1:1 exchange rate
            package_name = f'Custom Purchase: {coins} MET'
        elif package_id and package_id in COIN_PACKAGES:
            # Package purchase
            package = COIN_PACKAGES[package_id]
            amount = package['amount']
            coins = package['coins']
            package_name = package['name']
        else:
            return jsonify({'success': False, 'error': 'Invalid package or amount'}), 400
        
        # Create receipt ID
        receipt_id = f"CC_{current_user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create order with Razorpay
        result = razorpay_service_instance.create_order(
            amount=amount,
            receipt_id=receipt_id,
            notes={
                'user_id': current_user.id,
                'username': current_user.username,
                'package': package_id if package_id else 'custom',
                'coins': coins,
                'mode': requested_mode
            }
        )
        
        if not result['success']:
            return jsonify({'success': False, 'error': result['error']}), 500
        
        # Save payment record in database
        payment_record = Payment(
            user_id=current_user.id,
            razorpay_order_id=result['order_id'],
            amount=amount,
            coins=coins,
            currency='INR',
            status='PENDING',
            payment_mode=requested_mode,  # Use requested mode
            notes=package_name
        )
        db.session.add(payment_record)
        db.session.commit()
        
        # Return order details for frontend
        return jsonify({
            'success': True,
            'order_id': result['order_id'],
            'amount': amount * 100,  # Razorpay needs paise
            'currency': 'INR',
            'key_id': result['key_id'],
            'name': 'CampusCoin',
            'description': f"{package['name']} - {coins} MET ({requested_mode.upper()} MODE)",
            'prefill': {
                'name': current_user.username,
                'email': current_user.profile.email if current_user.profile else f"{current_user.username.lower().replace(' ', '')}@campus.edu"
            }
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@payment.route('/verify-payment', methods=['POST'])
@login_required
def verify_payment():
    """Verify payment and credit coins to user"""
    try:
        data = request.get_json()
        razorpay_order_id = data.get('razorpay_order_id')
        razorpay_payment_id = data.get('razorpay_payment_id')
        razorpay_signature = data.get('razorpay_signature')
        
        if not all([razorpay_order_id, razorpay_payment_id, razorpay_signature]):
            return jsonify({'success': False, 'error': 'Missing payment details'}), 400
        
        # Find payment record
        payment_record = Payment.query.filter_by(
            razorpay_order_id=razorpay_order_id,
            user_id=current_user.id
        ).first()
        
        if not payment_record:
            return jsonify({'success': False, 'error': 'Payment record not found'}), 404
        
        # Initialize Razorpay service with the mode used for this payment
        try:
            razorpay_service_instance = RazorpayService(mode=payment_record.payment_mode)
        except ValueError as e:
            return jsonify({'success': False, 'error': str(e)}), 500
        
        # Verify signature
        is_valid = razorpay_service_instance.verify_payment_signature(
            razorpay_order_id,
            razorpay_payment_id,
            razorpay_signature
        )
        
        if not is_valid:
            payment_record.status = 'FAILED'
            payment_record.notes = 'Signature verification failed'
            db.session.commit()
            return jsonify({'success': False, 'error': 'Invalid payment signature'}), 400
        
        # Update payment record
        payment_record.razorpay_payment_id = razorpay_payment_id
        payment_record.razorpay_signature = razorpay_signature
        payment_record.status = 'SUCCESS'
        payment_record.paid_at = datetime.utcnow()
        
        # � COIN PURCHASE: Mint new coins and transfer to user
        # This is different from rewards - purchases increase total supply
        bank_user = User.query.filter_by(role='bank').first()
        
        if not bank_user:
            payment_record.status = 'FAILED'
            payment_record.notes = 'Blockchain Centre not found'
            db.session.commit()
            return jsonify({'success': False, 'error': 'System error: Blockchain Centre not configured'}), 500
        
        # Create blockchain transaction for coin purchase
        tx_data = {
            "to": current_user.username,
            "from": "Blockchain Centre",
            "amount": payment_record.coins,
            "type": "TOPUP_PURCHASE",
            "payment_id": razorpay_payment_id,
            "order_id": razorpay_order_id,
            "fiat_amount": payment_record.amount,
            "currency": payment_record.currency,
            "timestamp": datetime.utcnow().timestamp()
        }
        get_blockchain().create_transaction(tx_data)
        get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
            db.session.commit()
            return jsonify({
                'success': False, 
                'error': f'⚠️ Insufficient Blockchain Centre Reserve!\n\nBank Reserve: {bank_user.coins if bank_user else 0} MET\nRequired: {payment_record.coins} MET\n\nPlease contact administrator.'
            }), 400
        
        # Deduct from Blockchain Centre reserve (smart contract execution)
        bank_user.coins -= payment_record.coins
        
        # Credit coins to user
        current_user.coins += payment_record.coins

        # Record top-up in blockchain ledger so it appears in bank logs
        tx_data = {
            "to": current_user.username,
            "from": "Blockchain Centre",
            "amount": payment_record.coins,
            "type": "TOPUP_PURCHASE",
            "payment_id": razorpay_payment_id,
            "mode": payment_record.payment_mode,
            "timestamp": datetime.utcnow().timestamp(),
            "bank_reserve_before": bank_user.coins + payment_record.coins,
            "bank_reserve_after": bank_user.coins
        }
        get_blockchain().create_transaction(tx_data)
        get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
        
        # Credit coins to user (minted from purchase)
        current_user.coins += payment_record.coins
        
        # Mint coins to Blockchain Centre reserve (maintain reserve balance)
        # This ensures the economic model stays balanced: purchases increase total supply
        bank_user.coins += payment_record.coins
        
        db.session.commit()
        
        # Log the transaction
        audit_log = AuditLog(
            user_id=current_user.id,
            action='COINS_PURCHASED',
            details=f"Purchased {payment_record.coins} MET for ₹{payment_record.amount} "
                   f"(Payment ID: {razorpay_payment_id}, Mode: {payment_record.payment_mode})"
        )
        db.session.add(audit_log)
        db.session.commit()
        
        # Send WhatsApp confirmation (non-blocking)
        try:
            if current_user.profile and current_user.profile.mobile_number:
                whatsapp_service.send_payment_confirmation({
                    'name': current_user.profile.full_name or current_user.username,
                    'mobile': current_user.profile.mobile_number,
                    'amount': payment_record.coins,
                    'from_user': 'Razorpay Purchase',
                    'new_balance': current_user.coins,
                    'transaction_id': razorpay_payment_id
                })
        except Exception as whatsapp_error:
            print(f"⚠️ WhatsApp notification failed (non-blocking): {whatsapp_error}")
        
        return jsonify({
            'success': True,
            'coins_credited': payment_record.coins,
            'new_balance': current_user.coins,
            'message': f'Successfully purchased {payment_record.coins} MET!'
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@payment.route('/payment-history')
@login_required
def payment_history():
    """View payment history"""
    payments = Payment.query.filter_by(user_id=current_user.id).order_by(Payment.created_at.desc()).all()
    return render_template('payment_history.html', payments=payments)

@payment.route('/webhook', methods=['POST'])
def webhook():
    """
    Razorpay webhook endpoint for payment notifications
    Configure this URL in Razorpay dashboard: https://your-domain.com/payment/webhook
    """
    if not razorpay_service:
        return jsonify({'success': False}), 500
    
    try:
        # Get webhook signature
        webhook_signature = request.headers.get('X-Razorpay-Signature')
        webhook_secret = razorpay_service.key_secret
        
        # Verify webhook signature
        payload = request.get_data()
        expected_signature = hmac.new(
            webhook_secret.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(expected_signature, webhook_signature):
            return jsonify({'success': False, 'error': 'Invalid signature'}), 400
        
        # Process webhook event
        data = request.get_json()
        event = data.get('event')
        
        if event == 'payment.captured':
            payment_entity = data['payload']['payment']['entity']
            # Handle successful payment
            # You can add additional processing here
            pass
        
        elif event == 'payment.failed':
            payment_entity = data['payload']['payment']['entity']
            # Handle failed payment
            pass
        
        return jsonify({'success': True})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
