from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import UniqueConstraint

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
    semester = db.Column(db.Integer, nullable=True)
    program_stream = db.Column(db.String(50), nullable=True)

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
    status = db.Column(db.String(20), default='PENDING')  # 'PENDING', 'APPROVED', 'REJECTED', 'ACTIVE', 'COMPLETED', 'CANCELLED'
    
    # Approval System
    approval_status = db.Column(db.String(20), default='PENDING')  # 'PENDING', 'APPROVED', 'REJECTED'
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    approval_notes = db.Column(db.Text, nullable=True)
    
    # Coin Rewards
    coin_pool = db.Column(db.Integer, default=0)  # Total coins available for this competition
    coin_reward_first = db.Column(db.Integer, default=0)  # Coins for 1st place
    coin_reward_second = db.Column(db.Integer, default=0)  # Coins for 2nd place
    coin_reward_third = db.Column(db.Integer, default=0)  # Coins for 3rd place
    coin_reward_participation = db.Column(db.Integer, default=0)  # Coins for participation
    
    creator = db.relationship('User', foreign_keys=[created_by], backref='competitions_created')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='competitions_approved')

class CourseAssignment(db.Model):
    """Lecturer-created course assignments that require bank approval."""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    reward_coins = db.Column(db.Integer, default=0)
    video_url = db.Column(db.String(500), nullable=True)
    semester = db.Column(db.Integer, default=1)
    program_stream = db.Column(db.String(50), nullable=True)

    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    status = db.Column(db.String(20), default='PENDING')  # PENDING, LIVE, REJECTED
    approval_status = db.Column(db.String(20), default='PENDING')  # PENDING, APPROVED, REJECTED
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    approval_notes = db.Column(db.Text, nullable=True)

    creator = db.relationship('User', foreign_keys=[created_by], backref='courses_created')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='courses_approved')

class CourseCompletion(db.Model):
    """Tracks which students completed approved course assignments."""
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course_assignment.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)
    awarded_coins = db.Column(db.Integer, default=0)

    __table_args__ = (
        UniqueConstraint('course_id', 'student_id', name='uq_course_completion_student'),
    )

    course = db.relationship('CourseAssignment', backref='completions')
    student = db.relationship('User', backref='course_completions')


class CourseTask(db.Model):
    """Multiple assignment tasks under a course."""
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course_assignment.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    instructions = db.Column(db.Text, nullable=True)
    video_url = db.Column(db.String(500), nullable=True)
    reward_coins = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    course = db.relationship('CourseAssignment', backref='tasks')
    creator = db.relationship('User', foreign_keys=[created_by], backref='course_tasks_created')


class CourseTaskCompletion(db.Model):
    """Tracks which students completed which course task."""
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('course_task.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)
    awarded_coins = db.Column(db.Integer, default=0)

    __table_args__ = (
        UniqueConstraint('task_id', 'student_id', name='uq_course_task_completion_student'),
    )

    task = db.relationship('CourseTask', backref='completions')
    student = db.relationship('User', backref='course_task_completions')


class CourseStudentAssignment(db.Model):
    """Manual mapping of students assigned to a semester course."""
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course_assignment.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('course_id', 'student_id', name='uq_course_student_assignment'),
    )

    course = db.relationship('CourseAssignment', backref='student_assignments')
    student = db.relationship('User', foreign_keys=[student_id], backref='assigned_courses')
    assigner = db.relationship('User', foreign_keys=[assigned_by], backref='course_assignments_made')


class CourseAttendance(db.Model):
    """Per-course attendance marking for assigned students."""
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course_assignment.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False)
    present = db.Column(db.Boolean, default=False)
    reward_credited = db.Column(db.Boolean, default=False)
    emotion_label = db.Column(db.String(30), nullable=True)
    mark_method = db.Column(db.String(20), default='MANUAL')  # MANUAL, FACE
    marked_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    marked_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('course_id', 'student_id', 'attendance_date', name='uq_course_attendance_daily'),
    )

    course = db.relationship('CourseAssignment', backref='attendance_rows')
    student = db.relationship('User', foreign_keys=[student_id], backref='course_attendance_rows')
    marker = db.relationship('User', foreign_keys=[marked_by], backref='course_attendance_markings')

class AttendanceSubject(db.Model):
    """Subjects used for attendance tracking."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    code = db.Column(db.String(30), nullable=False, unique=True)
    course_name = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AttendanceEnrollment(db.Model):
    """Random/managed mapping of student + lecturer + subject."""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lecturer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('attendance_subject.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('student_id', 'subject_id', name='uq_attendance_student_subject'),
    )

    student = db.relationship('User', foreign_keys=[student_id], backref='attendance_subjects')
    lecturer = db.relationship('User', foreign_keys=[lecturer_id], backref='attendance_batches')
    subject = db.relationship('AttendanceSubject', backref='enrollments')

class StudentFaceProfile(db.Model):
    """Stores student face descriptor registered from face-api.js."""
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    descriptor_json = db.Column(db.Text, nullable=False)
    sample_image = db.Column(db.Text, nullable=True)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    student = db.relationship('User', backref=db.backref('face_profile', uselist=False))

class AttendanceRecord(db.Model):
    """Day-wise attendance mark by lecturer for an enrollment."""
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('attendance_enrollment.id'), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False)
    present = db.Column(db.Boolean, default=False)
    marked_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    marked_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('enrollment_id', 'attendance_date', name='uq_attendance_enrollment_date'),
    )

    enrollment = db.relationship('AttendanceEnrollment', backref='records')
    marker = db.relationship('User', backref='attendance_markings')

class AttendanceRewardRequest(db.Model):
    """Lecturer request for attendance-based coin allocation."""
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('attendance_enrollment.id'), nullable=False)
    lecturer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    attendance_percentage = db.Column(db.Float, nullable=False)
    tier = db.Column(db.String(20), nullable=False)  # A90, B80, BELOW_80
    requested_coins = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(20), default='PENDING')  # PENDING, APPROVED, REJECTED
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    approval_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    enrollment = db.relationship('AttendanceEnrollment', backref='reward_requests')
    lecturer = db.relationship('User', foreign_keys=[lecturer_id], backref='attendance_reward_requests')
    student = db.relationship('User', foreign_keys=[student_id], backref='attendance_rewards_received')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='attendance_rewards_approved')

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

class CoinRequest(db.Model):
    """Track lecturer requests for reward coins"""
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    purpose = db.Column(db.Text, nullable=False)  # Why coins are needed
    request_type = db.Column(db.String(50), default='REWARD')  # 'REWARD', 'EVENT', 'OTHER'
    
    # Approval System
    status = db.Column(db.String(20), default='PENDING')  # 'PENDING', 'APPROVED', 'REJECTED'
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    approval_notes = db.Column(db.Text, nullable=True)
    
    # Timestamps
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Tracking
    coins_used = db.Column(db.Integer, default=0)  # How many coins already spent
    coins_remaining = db.Column(db.Integer, default=0)  # Remaining balance
    
    requester = db.relationship('User', foreign_keys=[requester_id], backref='coin_requests')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='coin_requests_approved')

class RewardRequest(db.Model):
    """Track user reward requests for conservation activities"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    activity_type = db.Column(db.String(100), nullable=False)
    activity_description = db.Column(db.Text, nullable=False)
    token_amount = db.Column(db.Integer, nullable=False)
    
    # Photo & Location Evidence
    photo_data = db.Column(db.Text, nullable=True)   # base64 encoded image
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    # Approval System
    status = db.Column(db.String(20), default='PENDING')  # 'PENDING', 'APPROVED', 'REJECTED'
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    
    # Timestamps
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', foreign_keys=[user_id], backref='reward_requests')
    approver = db.relationship('User', foreign_keys=[approved_by], backref='reward_requests_approved')
