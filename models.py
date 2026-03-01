from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    supabase_uid = db.Column(db.String(80), unique=True, nullable=True)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'admin' or 'student'
    coins = db.Column(db.Integer, default=0)
    is_approved = db.Column(db.Boolean, default=False)

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    full_name = db.Column(db.String(150), nullable=False)

    # Student fields
    register_number = db.Column(db.String(100), nullable=True)
    course = db.Column(db.String(50), nullable=True)

    # Faculty fields
    department = db.Column(db.String(100), nullable=True)
    employee_id = db.Column(db.String(100), nullable=True)

    # Merchant fields
    shop_name = db.Column(db.String(150), nullable=True)
    owner_name = db.Column(db.String(150), nullable=True)

    # Shared contact fields
    mobile_number = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), nullable=False)

    user = db.relationship('User', backref=db.backref('profile', uselist=False, lazy=True))

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    details = db.Column(db.Text, nullable=True)

    user = db.relationship('User', backref=db.backref('logs', lazy=True))

class TransactionRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lecturer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='PENDING') # 'PENDING', 'APPROVED', 'REJECTED'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    lecturer = db.relationship('User', foreign_keys=[lecturer_id], backref='requests_made')
    student = db.relationship('User', foreign_keys=[student_id], backref='requests_received')

class SettlementRequest(db.Model):
    """Track merchant settlement requests to blockchain center"""
    id = db.Column(db.Integer, primary_key=True)
    merchant_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='PENDING')  # 'PENDING', 'APPROVED', 'REJECTED'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    merchant = db.relationship('User', foreign_keys=[merchant_id], backref='settlement_requests')

class Payment(db.Model):
    """Track Razorpay payments for coin purchases"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Razorpay details
    razorpay_order_id = db.Column(db.String(100), unique=True, nullable=False)
    razorpay_payment_id = db.Column(db.String(100), unique=True, nullable=True)
    razorpay_signature = db.Column(db.String(200), nullable=True)
    
    # Amount details
    amount = db.Column(db.Float, nullable=False)  # Amount in INR
    coins = db.Column(db.Integer, nullable=False)  # Coins to be credited
    currency = db.Column(db.String(10), default='INR')
    
    # Status tracking
    status = db.Column(db.String(20), default='PENDING')  # PENDING, SUCCESS, FAILED, REFUNDED
    payment_mode = db.Column(db.String(10), default='test')  # test or live
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    paid_at = db.Column(db.DateTime, nullable=True)
    
    # Additional info
    notes = db.Column(db.Text, nullable=True)
    
    user = db.relationship('User', backref=db.backref('payments', lazy=True))

class BlockchainTransaction(db.Model):
    """Store blockchain transactions persistently"""
    id = db.Column(db.Integer, primary_key=True)
    block_index = db.Column(db.Integer, nullable=False)
    transaction_data = db.Column(db.Text, nullable=False)  # JSON string of transaction
    block_hash = db.Column(db.String(64), nullable=False)
    previous_hash = db.Column(db.String(64), nullable=False)
    timestamp = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        import json
        return json.loads(self.transaction_data)

class Competition(db.Model):
    """Track competitions and events for NFT awards"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    competition_type = db.Column(db.String(50), nullable=False)  # 'technical', 'sports', 'cultural', 'academic', 'other'
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=True)
    max_winners = db.Column(db.Integer, default=3)  # Top 3 positions
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='ACTIVE')  # 'ACTIVE', 'COMPLETED', 'CANCELLED'
    
    creator = db.relationship('User', foreign_keys=[created_by], backref='competitions_created')

class NFT(db.Model):
    """Store NFT certificates for achievements"""
    id = db.Column(db.Integer, primary_key=True)
    token_id = db.Column(db.String(100), unique=True, nullable=False)  # Unique NFT identifier
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    competition_id = db.Column(db.Integer, db.ForeignKey('competition.id'), nullable=True)
    
    # Certificate Details
    title = db.Column(db.String(200), nullable=False)  # e.g., "First Place - Hackathon 2026"
    description = db.Column(db.Text, nullable=True)
    achievement_type = db.Column(db.String(50), nullable=False)  # 'first_place', 'second_place', 'third_place', 'participation'
    
    # Visual Metadata
    image_url = db.Column(db.String(500), nullable=True)  # Certificate image
    rarity = db.Column(db.String(20), default='COMMON')  # 'COMMON', 'RARE', 'LEGENDARY'
    
    # Blockchain Integration
    blockchain_hash = db.Column(db.String(64), nullable=True)  # Hash of NFT minting transaction
    minted_at = db.Column(db.DateTime, default=datetime.utcnow)
    minted_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Who awarded it
    
    # Additional metadata (renamed from 'metadata' to avoid SQLAlchemy reserved word)
    nft_metadata = db.Column(db.Text, nullable=True)  # JSON string for extra attributes
    
    owner = db.relationship('User', foreign_keys=[owner_id], backref='nfts_owned')
    competition = db.relationship('Competition', backref='nfts_awarded')
    minter = db.relationship('User', foreign_keys=[minted_by], backref='nfts_minted')
