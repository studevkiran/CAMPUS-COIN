from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_required, current_user
from datetime import datetime
import os
import time
import random
import json
import re
from dotenv import load_dotenv
from sqlalchemy.exc import IntegrityError
from urllib.parse import urlparse, parse_qs

# Load environment variables from .env file if it exists
load_dotenv()

# Import models with error handling
try:
    from models import db, User, AuditLog, TransactionRequest, UserProfile, BlockchainTransaction, Competition, NFT, RewardRequest, CourseAssignment, CourseCompletion, CourseTask, CourseTaskCompletion, CourseStudentAssignment, CourseAttendance, AttendanceSubject, AttendanceEnrollment, StudentFaceProfile, AttendanceRecord, AttendanceRewardRequest
    from auth import auth as auth_blueprint
    from blockchain import Blockchain
    from network import NetworkSimulator
    from whatsapp_service import whatsapp_service
    from sqlalchemy import inspect, text, func, or_
    MODELS_IMPORTED = True
except Exception as import_error:
    print(f"⚠️ CRITICAL: Model import failed: {import_error}")
    import traceback
    print(traceback.format_exc())
    # Create minimal db placeholder to prevent crashes
    from flask_sqlalchemy import SQLAlchemy
    db = SQLAlchemy()
    MODELS_IMPORTED = False

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-this-in-prod')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
}

# Session configuration for serverless
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour

# Database configuration: Priority order
# 1. POSTGRES_URL (Vercel Postgres)
# 2. DATABASE_URL (custom database)
# 3. SQLite (/tmp on Vercel, instance/ locally)
database_url = os.environ.get('POSTGRES_URL') or os.environ.get('DATABASE_URL')
if database_url:
    # Production database (PostgreSQL, MySQL, etc.)
    # Handle postgres:// vs postgresql:// prefix
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    
    # Clean up URL - remove any Supabase-specific or invalid parameters
    # Keep only standard PostgreSQL connection parameters
    if '?' in database_url:
        base_url, params = database_url.split('?', 1)
        # Filter to keep only valid PostgreSQL connection parameters
        valid_params = []
        for param in params.split('&'):
            key = param.split('=')[0] if '=' in param else param
            # Allow standard PostgreSQL parameters, reject Supabase-specific ones
            if key in ['sslmode', 'sslrootcert', 'sslcert', 'sslkey', 'connect_timeout', 
                      'application_name', 'options', 'keepalives', 'keepalives_idle']:
                valid_params.append(param)
        
        # Reconstruct URL with only valid parameters
        if valid_params:
            database_url = f"{base_url}?{'&'.join(valid_params)}"
        else:
            database_url = base_url
    
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
elif os.environ.get('VERCEL'):
    # Vercel environment: use /tmp (ephemeral, resets between deployments)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////tmp/db.sqlite'
else:
    # Local development: use instance folder
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite'

db.init_app(app)

ATTENDANCE_REWARD_CONTRACT = {
    "A90": {"min_percentage": 90, "coins": 80},
    "B80": {"min_percentage": 80, "coins": 40},
    "BELOW_80": {"min_percentage": 0, "coins": 0},
}
ATTENDANCE_INSTANT_REWARD = 5

SEMESTER_NUMBERS = [1, 2, 3, 4, 5, 6]
PROGRAM_STREAMS = ['BCA', 'B.COM', 'BBA']


def _is_faculty_role(role):
    return role in ['lecturer', 'faculty']


def ensure_schema_compatibility():
    """Add newly introduced columns to existing databases without manual migrations."""
    inspector = inspect(db.engine)

    try:
        tables = inspector.get_table_names()

        if 'user' in tables:
            user_columns = [column['name'] for column in inspector.get_columns('user')]
            if 'supabase_uid' not in user_columns:
                db.session.execute(text("ALTER TABLE \"user\" ADD COLUMN supabase_uid VARCHAR(80)"))

        if 'user_profile' in tables:
            profile_columns = [column['name'] for column in inspector.get_columns('user_profile')]
            if 'department' not in profile_columns:
                db.session.execute(text("ALTER TABLE user_profile ADD COLUMN department VARCHAR(100)"))
            if 'employee_id' not in profile_columns:
                db.session.execute(text("ALTER TABLE user_profile ADD COLUMN employee_id VARCHAR(100)"))
            if 'shop_name' not in profile_columns:
                db.session.execute(text("ALTER TABLE user_profile ADD COLUMN shop_name VARCHAR(150)"))
            if 'owner_name' not in profile_columns:
                db.session.execute(text("ALTER TABLE user_profile ADD COLUMN owner_name VARCHAR(150)"))
            if 'semester' not in profile_columns:
                db.session.execute(text("ALTER TABLE user_profile ADD COLUMN semester INTEGER"))
            if 'program_stream' not in profile_columns:
                db.session.execute(text("ALTER TABLE user_profile ADD COLUMN program_stream VARCHAR(50)"))
        
        # Ensure new tables exist (blockchain_transaction, competition, nft, coin_request, reward_request)
        missing_tables = []
        if 'blockchain_transaction' not in tables:
            missing_tables.append('blockchain_transaction')
        if 'competition' not in tables:
            missing_tables.append('competition')
        if 'nft' not in tables:
            missing_tables.append('nft')
        if 'coin_request' not in tables:
            missing_tables.append('coin_request')
        if 'reward_request' not in tables:
            missing_tables.append('reward_request')
        if 'course_assignment' not in tables:
            missing_tables.append('course_assignment')
        if 'course_completion' not in tables:
            missing_tables.append('course_completion')
        if 'attendance_subject' not in tables:
            missing_tables.append('attendance_subject')
        if 'attendance_enrollment' not in tables:
            missing_tables.append('attendance_enrollment')
        if 'student_face_profile' not in tables:
            missing_tables.append('student_face_profile')
        if 'attendance_record' not in tables:
            missing_tables.append('attendance_record')
        if 'attendance_reward_request' not in tables:
            missing_tables.append('attendance_reward_request')
        if 'course_student_assignment' not in tables:
            missing_tables.append('course_student_assignment')
        if 'course_attendance' not in tables:
            missing_tables.append('course_attendance')
            
        if missing_tables:
            print(f"Creating missing tables: {', '.join(missing_tables)}")
            db.create_all()

        # Add new columns to reward_request if missing
        if 'reward_request' in tables:
            rr_columns = [col['name'] for col in inspector.get_columns('reward_request')]
            if 'photo_data' not in rr_columns:
                db.session.execute(text('ALTER TABLE reward_request ADD COLUMN photo_data TEXT'))
            if 'latitude' not in rr_columns:
                db.session.execute(text('ALTER TABLE reward_request ADD COLUMN latitude FLOAT'))
            if 'longitude' not in rr_columns:
                db.session.execute(text('ALTER TABLE reward_request ADD COLUMN longitude FLOAT'))

        # Add new columns to competition if missing (approval + coin reward fields)
        if 'competition' in tables:
            comp_columns = [col['name'] for col in inspector.get_columns('competition')]
            if 'approval_status' not in comp_columns:
                db.session.execute(text("ALTER TABLE competition ADD COLUMN approval_status VARCHAR(20) DEFAULT 'PENDING'"))
            if 'coin_pool' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN coin_pool INTEGER DEFAULT 0'))
            if 'coin_reward_first' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN coin_reward_first INTEGER DEFAULT 0'))
            if 'coin_reward_second' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN coin_reward_second INTEGER DEFAULT 0'))
            if 'coin_reward_third' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN coin_reward_third INTEGER DEFAULT 0'))
            if 'coin_reward_participation' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN coin_reward_participation INTEGER DEFAULT 0'))
            if 'approved_by' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN approved_by INTEGER'))
            if 'approved_at' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN approved_at TIMESTAMP'))
            if 'approval_notes' not in comp_columns:
                db.session.execute(text('ALTER TABLE competition ADD COLUMN approval_notes TEXT'))

        # Add missing columns to coin_request if it exists
        if 'coin_request' in tables:
            cr_columns = [col['name'] for col in inspector.get_columns('coin_request')]
            if 'approved_by' not in cr_columns:
                db.session.execute(text('ALTER TABLE coin_request ADD COLUMN approved_by INTEGER'))
            if 'approved_at' not in cr_columns:
                db.session.execute(text('ALTER TABLE coin_request ADD COLUMN approved_at TIMESTAMP'))
            if 'approval_notes' not in cr_columns:
                db.session.execute(text('ALTER TABLE coin_request ADD COLUMN approval_notes TEXT'))
            if 'coins_used' not in cr_columns:
                db.session.execute(text('ALTER TABLE coin_request ADD COLUMN coins_used INTEGER DEFAULT 0'))
            if 'coins_remaining' not in cr_columns:
                db.session.execute(text('ALTER TABLE coin_request ADD COLUMN coins_remaining INTEGER DEFAULT 0'))

        # Add missing columns to reward_request if it exists
        if 'reward_request' in tables:
            rr2_columns = [col['name'] for col in inspector.get_columns('reward_request')]
            if 'approved_by' not in rr2_columns:
                db.session.execute(text('ALTER TABLE reward_request ADD COLUMN approved_by INTEGER'))
            if 'approved_at' not in rr2_columns:
                db.session.execute(text('ALTER TABLE reward_request ADD COLUMN approved_at TIMESTAMP'))
            if 'rejection_reason' not in rr2_columns:
                db.session.execute(text('ALTER TABLE reward_request ADD COLUMN rejection_reason TEXT'))

        if 'course_assignment' in tables:
            ca_columns = [col['name'] for col in inspector.get_columns('course_assignment')]
            if 'video_url' not in ca_columns:
                db.session.execute(text('ALTER TABLE course_assignment ADD COLUMN video_url VARCHAR(500)'))
            if 'semester' not in ca_columns:
                db.session.execute(text('ALTER TABLE course_assignment ADD COLUMN semester INTEGER DEFAULT 1'))
            if 'program_stream' not in ca_columns:
                db.session.execute(text('ALTER TABLE course_assignment ADD COLUMN program_stream VARCHAR(50)'))

        if 'course_attendance' in tables:
            cat_columns = [col['name'] for col in inspector.get_columns('course_attendance')]
            if 'reward_credited' not in cat_columns:
                db.session.execute(text('ALTER TABLE course_attendance ADD COLUMN reward_credited BOOLEAN DEFAULT FALSE'))
            if 'emotion_label' not in cat_columns:
                db.session.execute(text('ALTER TABLE course_attendance ADD COLUMN emotion_label VARCHAR(30)'))

        db.session.commit()
    except Exception as schema_error:
        db.session.rollback()
        print(f"Schema compatibility note: {schema_error}")

# Create tables if they don't exist (for serverless environments)
if MODELS_IMPORTED:
    with app.app_context():
        try:
            db.create_all()
            ensure_schema_compatibility()
            print("✅ Database initialized successfully")
        except Exception as e:
            print(f"⚠️ Database initialization error: {e}")
            import traceback
            print(traceback.format_exc())
else:
    print("⚠️ SKIPPING database initialization - models import failed")

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    if not MODELS_IMPORTED:
        return None
    try:
        return User.query.get(int(user_id))
    except:
        return None

# Custom Jinja2 Filter for Timestamp Formatting
from datetime import datetime as dt

@app.template_filter('format_timestamp')
def format_timestamp(timestamp):
    """Convert Unix timestamp to readable date"""
    try:
        return dt.fromtimestamp(float(timestamp)).strftime('%Y-%m-%d %H:%M:%S')
    except:
        return '-'

# Initialize Network Simulator and Blockchain only if models imported
if MODELS_IMPORTED:
    try:
        net_sim = NetworkSimulator()
        edu_chain = Blockchain(db=db)
    except Exception as e:
        print(f"⚠️ Blockchain/Network init failed: {e}")
        net_sim = None
        edu_chain = None
else:
    net_sim = None
    edu_chain = None

def get_blockchain():
    """Get blockchain instance and ensure it's loaded from database"""
    if edu_chain:
        edu_chain.ensure_loaded()
        return edu_chain
    return None

# Register auth blueprint only if models imported
if MODELS_IMPORTED:
    try:
        app.register_blueprint(auth_blueprint)
    except Exception as e:
        print(f"⚠️ Auth blueprint registration failed: {e}")

# Register payment routes
try:
    from payment_routes import payment as payment_blueprint
    app.register_blueprint(payment_blueprint, url_prefix='/payment')
except Exception as e:
    print(f"⚠️ Payment routes registration failed: {e}")

# Main Blueprint for non-auth routes
from flask import Blueprint
main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/setup')
def setup_database():
    """Quick database setup page for first-time deployment"""
    return render_template('setup_database.html')

@main.route('/privacy-policy')
def privacy_policy():
    return render_template('privacy_policy.html')

@main.route('/terms-and-conditions')
def terms_and_conditions():
    return render_template('terms_and_conditions.html')

@main.route('/refund-cancellation-policy')
def refund_cancellation_policy():
    return render_template('refund_cancellation_policy.html')

@main.route('/contact-support')
def contact_support():
    return render_template('contact_support.html')

@main.route('/about')
def about():
    return render_template('about.html')

@main.route('/health')
def health():
    """Health check endpoint for debugging"""
    import os
    from models import User
    try:
        # Test database connection
        user_count = User.query.count()
        db_status = f"Connected - {user_count} users"
    except Exception as e:
        db_status = f"Error: {str(e)[:100]}"
    
    return {
        'status': 'ok',
        'database': db_status,
        'secret_key_set': bool(app.config.get('SECRET_KEY')),
        'secret_key_length': len(app.config.get('SECRET_KEY', '')),
        'environment': os.environ.get('VERCEL', 'local'),
        'session_config': {
            'secure': app.config.get('SESSION_COOKIE_SECURE'),
            'httponly': app.config.get('SESSION_COOKIE_HTTPONLY'),
            'samesite': app.config.get('SESSION_COOKIE_SAMESITE')
        }
    }

@main.route('/admin/seed-database')
def seed_database_now():
    """One-time endpoint to seed database with users"""
    from werkzeug.security import generate_password_hash
    try:
        # Define users same as seed_users.py
        users = [
            ("Chirag Modi", "bank", "8080053822"),
            ("Dr. Chandrajit Mohan", "lecturer", None),
            ("Arvind G", "lecturer", None),
            ("Shivaprasad D L", "lecturer", None),
            ("Suchithra N", "lecturer", None),
            ("Minu B V", "lecturer", None),
            ("Yashaswini K", "lecturer", None),
            ("Abhilasha C", "lecturer", None),
            ("Yashaswini B", "lecturer", None),
            ("KIRAN", "student", None),
            ("Vidyashree C", "student", None),
            ("Sunil V", "student", None),
            ("Kushal", "student", None),
            ("Rudani Jay Kumar", "student", None),
            ("Library", "merchant", None),
            ("Canteen", "merchant", None),
            ("Stationary", "merchant", None),
            ("Event", "merchant", None)
        ]
        
        default_password = "123456"
        default_hashed = generate_password_hash(default_password, method='pbkdf2:sha256')
        
        created = []
        updated = []
        existing = []
        
        for user_data in users:
            username = user_data[0]
            role = user_data[1]
            custom_password = user_data[2] if len(user_data) > 2 else None
            
            if custom_password:
                hashed_pw = generate_password_hash(custom_password, method='pbkdf2:sha256')
                password_display = custom_password
            else:
                hashed_pw = default_hashed
                password_display = default_password
            
            existing_user = User.query.filter_by(username=username).first()
            if not existing_user:
                # Set initial coins for Blockchain Centre (Chirag Modi)
                initial_coins = 10000 if username == "Chirag Modi" else 0
                
                new_user = User(
                    username=username,
                    password=hashed_pw,
                    role=role,
                    coins=initial_coins,
                    is_approved=True
                )
                db.session.add(new_user)
                coins_msg = f" + {initial_coins} MET" if initial_coins > 0 else ""
                created.append(f"{username} ({role}){coins_msg}")
            else:
                if custom_password:
                    existing_user.password = hashed_pw
                    existing_user.is_approved = True
                    # Also ensure Chirag Modi has initial coins if he exists
                    if username == "Chirag Modi" and existing_user.coins == 0:
                        existing_user.coins = 10000
                        updated.append(f"{username} - password + 10000 MET coins")
                    else:
                        updated.append(f"{username} - password updated")
                else:
                    existing.append(f"{username} ({role})")
        
        db.session.commit()
        
        return {
            'status': 'success',
            'message': 'Database seeded successfully!',
            'created': created,
            'updated': updated,
            'already_existed': existing,
            'total_users': User.query.count(),
            'next_step': 'Go to /login and try: Chirag Modi / 8080053822'
        }
        
    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': str(e)}, 500

@main.route('/admin/check-users')
def check_users():
    """Debug endpoint to check what users exist"""
    try:
        all_users = User.query.all()
        chirag = User.query.filter_by(username='Chirag Modi').first()
        
        return {
            'total_users': len(all_users),
            'users': [{'username': u.username, 'role': u.role, 'approved': u.is_approved} for u in all_users],
            'chirag_modi_exists': chirag is not None,
            'chirag_details': {
                'username': chirag.username,
                'role': chirag.role,
                'approved': chirag.is_approved
            } if chirag else None
        }
    except Exception as e:
        return {'status': 'error', 'message': str(e)}, 500


@main.route('/dashboard', methods=['GET', 'POST'])
@login_required
def student_dashboard():
    # Redirect based on role if not student
    if current_user.role == 'bank': return redirect(url_for('main.bank_dashboard'))
    if _is_faculty_role(current_user.role): return redirect(url_for('main.lecturer_dashboard'))
    if current_user.role == 'merchant': return redirect(url_for('main.merchant_dashboard'))
    if current_user.role == 'admin': return redirect(url_for('main.admin_dashboard'))

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'pay':
            recipient = request.form.get('recipient')
            amount = int(request.form.get('amount'))

            if amount <= 0:
                flash('Amount must be greater than zero.', 'danger')
                return redirect(url_for('main.student_dashboard'))
            
            merchant = User.query.filter_by(username=recipient, role='merchant').first()
            
            if current_user.coins < amount:
                flash('Insufficient Funds!', 'danger')
            elif merchant:
                 # 1. Create Transaction
                tx_data = {
                    "to": recipient,
                    "from": current_user.username,
                    "amount": amount,
                    "type": "PAYMENT",
                    "timestamp": time.time()
                }
                get_blockchain().create_transaction(tx_data)
                get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
                
                # 2. Update Balances
                current_user.coins -= amount
                merchant.coins += amount
                db.session.commit()
                
                flash(f'Paid {amount} MET to {recipient}.', 'success')
                
                # 3. Send WhatsApp notifications (non-blocking)
                whatsapp_sent = False
                try:
                    # NOTE: Merchant notification uses 'campuscoin_merchant' template
                    # which needs to be approved in Infobip dashboard before it will work
                    # Notify merchant
                    if merchant.profile and merchant.profile.mobile_number:
                        result = whatsapp_service.send_merchant_payment_notification({
                            'merchant_name': merchant.profile.full_name or merchant.username,
                            'mobile': merchant.profile.mobile_number,
                            'amount': amount,
                            'customer_name': current_user.profile.full_name if current_user.profile else current_user.username,
                            'new_balance': merchant.coins,
                            'transaction_id': f'TXN{int(time.time())}'
                        })
                        if result.get('success'):
                            whatsapp_sent = True
                    
                    # Notify student (sender)
                    if current_user.profile and current_user.profile.mobile_number:
                        result = whatsapp_service.send_payment_confirmation({
                            'name': current_user.profile.full_name or current_user.username,
                            'mobile': current_user.profile.mobile_number,
                            'amount': amount,
                            'from_user': recipient,
                            'transaction_id': f'TXN{int(time.time())}',
                            'new_balance': current_user.coins
                        })
                        if result.get('success'):
                            whatsapp_sent = True
                            flash('📱 WhatsApp confirmation sent!', 'info')
                    
                    # Check if WhatsApp was attempted but failed
                    if not whatsapp_sent:
                        if not current_user.profile or not current_user.profile.mobile_number:
                            flash('⚠️ Add mobile number in profile to receive WhatsApp notifications', 'warning')
                        else:
                            flash('⚠️ WhatsApp notification unavailable', 'warning')
                            
                except Exception as whatsapp_error:
                    print(f"⚠️ WhatsApp notification failed (non-blocking): {whatsapp_error}")
                    flash('⚠️ Payment successful but WhatsApp notification failed', 'warning')
            else:
                flash('Merchant not found.', 'danger')
        
        elif action == 'complete_course':
            try:
                # Check if already completed
                already_done = RewardRequest.query.filter_by(
                    user_id=current_user.id,
                    activity_type='conservation_course',
                    status='APPROVED'
                ).first()
                if already_done:
                    flash('You have already completed this course and received your reward.', 'warning')
                else:
                    COURSE_REWARD = 150  # Fixed reward for completing the featured course
                    # Credit coins directly to user
                    current_user.coins += COURSE_REWARD
                    # Record it as an auto-approved reward request
                    course_req = RewardRequest(
                        user_id=current_user.id,
                        activity_type='conservation_course',
                        activity_description='Completed Featured Video Course',
                        token_amount=COURSE_REWARD,
                        status='APPROVED',
                        approved_by=current_user.id,
                        approved_at=dt.utcnow()
                    )
                    db.session.add(course_req)
                    # Record blockchain transaction
                    tx_data = {"from": "CampusCoin System", "to": current_user.username,
                               "amount": COURSE_REWARD, "type": "COURSE_REWARD",
                               "activity": "Video Course Completion"}
                    get_blockchain().create_transaction(tx_data)
                    db.session.commit()
                    flash(f'🎓 Congratulations! Course completed! You earned {COURSE_REWARD} MET tokens!', 'success')
            except Exception as e:
                db.session.rollback()
                print(f'Course completion error: {e}')
                flash('Error processing course completion. Please try again.', 'danger')

        elif action == 'request_reward':
            try:
                # Fixed coin amounts per activity - not user-customizable
                ACTIVITY_FIXED_AMOUNTS = {
                    'wildlife_sighting': 40,
                    'nest_monitoring': 75,
                    'cleanup_drive': 35,
                    'tree_planting': 20,
                    'eco_tour_guide': 60,
                    'conservation_course': 150,
                    'habitat_assessment': 90,
                    'awareness_session': 45,
                }
                activity_type = request.form.get('activity_type')
                activity_description = request.form.get('activity_description')
                photo_data = request.form.get('photo_data', '')  # base64 from JS
                latitude = request.form.get('latitude', '')
                longitude = request.form.get('longitude', '')
                
                if not activity_type or not activity_description:
                    flash('Please fill all fields', 'danger')
                    return redirect(url_for('main.student_dashboard'))
                
                token_amount = ACTIVITY_FIXED_AMOUNTS.get(activity_type, 0)
                if token_amount <= 0:
                    flash('Invalid activity type selected', 'danger')
                    return redirect(url_for('main.student_dashboard'))
                
                # Create reward request with fixed amount + evidence
                new_request = RewardRequest(
                    user_id=current_user.id,
                    activity_type=activity_type,
                    activity_description=activity_description,
                    token_amount=token_amount,
                    status='PENDING',
                    photo_data=photo_data if photo_data else None,
                    latitude=float(latitude) if latitude else None,
                    longitude=float(longitude) if longitude else None
                )
                db.session.add(new_request)
                db.session.commit()
                
                flash(f'✅ Reward request submitted! Awaiting Faculty approval for {token_amount} MET', 'success')
            except Exception as e:
                db.session.rollback()
                print(f"⚠️ Reward request error: {e}")
                flash(f'Error submitting request. Please contact administrator.', 'danger')

    # Force refresh current_user from database to get updated coin balance
    db.session.refresh(current_user)
    
    merchants = User.query.filter_by(role='merchant', is_approved=True).all()
    
    # Check if user has already completed the featured video course
    course_completed = False
    try:
        course_completed = RewardRequest.query.filter_by(
            user_id=current_user.id,
            activity_type='conservation_course',
            status='APPROVED'
        ).first() is not None
    except Exception:
        pass
    
    # Get user's NFTs (with error handling for new table)
    user_nfts = []
    try:
        user_nfts = NFT.query.filter_by(owner_id=current_user.id).order_by(NFT.minted_at.desc()).all()
    except Exception as e:
        print(f"NFT query note: {e}")  # Table might not exist yet
    
    return render_template('dashboard.html', 
                         name=current_user.username, 
                         coins=current_user.coins, 
                         blockchain=get_blockchain().chain, 
                         merchants=merchants,
                         nfts=user_nfts,
                         course_completed=course_completed)

@main.route('/course', methods=['GET', 'POST'])
@login_required
def featured_course():
    return redirect(url_for('main.academics_hub'))


def _normalize_program_stream(value):
    raw = (value or '').strip().upper()
    alias_map = {
        'BCOM': 'B.COM',
        'B COM': 'B.COM',
        'BCA': 'BCA',
        'BBA': 'BBA',
    }
    normalized = alias_map.get(raw, raw)
    return normalized if normalized in PROGRAM_STREAMS else ''


def _profile_program_stream(profile):
    if not profile:
        return ''

    stream = _normalize_program_stream(getattr(profile, 'program_stream', None))
    if stream:
        return stream

    for candidate in [(profile.course or '').upper()]:
        if 'B.COM' in candidate or 'BCOM' in candidate:
            return 'B.COM'
        if 'BCA' in candidate:
            return 'BCA'
        if 'BBA' in candidate:
            return 'BBA'
    return ''


def _profile_semester(profile):
    if not profile:
        return None

    sem = getattr(profile, 'semester', None)
    if isinstance(sem, int) and sem in SEMESTER_NUMBERS:
        return sem

    course_text = (profile.course or '').lower()
    for sem_num in SEMESTER_NUMBERS:
        if f'sem {sem_num}' in course_text or f'semester {sem_num}' in course_text:
            return sem_num
    return None


def _students_for_semester(semester):
    students = User.query.filter_by(role='student', is_approved=True).all()
    if not students:
        return []

    filtered = []
    for student in students:
        profile = student.profile
        if not profile or not profile.course:
            continue
        course_text = profile.course.lower()
        if f'sem {semester}' in course_text or f'semester {semester}' in course_text:
            filtered.append(student)

    # Fallback when legacy profiles do not store semester.
    return filtered if filtered else students


def _students_for_program_and_semester(program_stream, semester):
    stream = _normalize_program_stream(program_stream)
    students = User.query.filter_by(role='student', is_approved=True).all()
    return [
        student for student in students
        if _profile_program_stream(student.profile) == stream and _profile_semester(student.profile) == semester
    ]


def _course_attendance_summary(course_id, student_id):
    rows = CourseAttendance.query.filter_by(course_id=course_id, student_id=student_id).all()
    total_classes = len(rows)
    present_count = len([row for row in rows if row.present])
    percentage = round((present_count / total_classes) * 100, 2) if total_classes > 0 else 0.0
    tier, eligible_coins = _get_attendance_reward_for_percentage(percentage)
    return {
        'total_classes': total_classes,
        'present_count': present_count,
        'percentage': percentage,
        'tier': tier,
        'eligible_coins': eligible_coins,
    }


def _youtube_embed_url(raw_url):
    """Return normalized embeddable YouTube URL or None if invalid."""
    if not raw_url:
        return None

    value = raw_url.strip()
    if not value:
        return None

    if not value.startswith('http://') and not value.startswith('https://'):
        value = f'https://{value}'

    try:
        parsed = urlparse(value)
    except Exception:
        return None

    host = (parsed.netloc or '').lower().replace('www.', '')
    path = (parsed.path or '').strip('/')
    video_id = None

    if host == 'youtu.be':
        video_id = path.split('/')[0] if path else None
    elif host.endswith('youtube.com'):
        if path == 'watch':
            video_id = parse_qs(parsed.query).get('v', [None])[0]
        elif path.startswith('embed/'):
            video_id = path.split('/', 1)[1]
        elif path.startswith('shorts/'):
            video_id = path.split('/', 1)[1]

    if not video_id:
        return None

    video_id = video_id.split('&')[0].split('?')[0].strip()
    if not re.match(r'^[A-Za-z0-9_-]{11}$', video_id):
        return None

    return f'https://www.youtube.com/embed/{video_id}'


@main.route('/academics', methods=['GET'])
@login_required
def academics_hub():
    if current_user.role == 'bank':
        flash('Academics are managed by lecturers and students.', 'info')
        return redirect(url_for('main.bank_dashboard', tab='approvals'))

    return render_template(
        'academics_hub.html',
        semesters=SEMESTER_NUMBERS,
        is_student=current_user.role == 'student',
    )


@main.route('/academics/semester/<int:semester>', methods=['GET', 'POST'])
@login_required
def academics_semester(semester):
    if semester not in SEMESTER_NUMBERS:
        flash('Invalid semester selected.', 'danger')
        return redirect(url_for('main.academics_hub'))

    if current_user.role not in ['student', 'lecturer', 'faculty', 'admin']:
        flash('Only students and lecturers can access academics.', 'danger')
        return redirect(url_for('main.index'))

    if request.method == 'POST' and (_is_faculty_role(current_user.role) or current_user.role == 'admin'):
        action = request.form.get('action')
        if action == 'create_course':
            title = (request.form.get('title') or '').strip()
            description = (request.form.get('description') or '').strip()
            video_url = None
            reward_coins = 0

            if not title:
                flash('Subject title is required.', 'danger')
                return redirect(url_for('main.academics_semester', semester=semester))

            lecturer_stream = _profile_program_stream(current_user.profile)
            selected_stream = _normalize_program_stream(request.form.get('program_stream'))
            if not selected_stream and not lecturer_stream:
                flash('Select a valid program stream (BCA/B.COM/BBA).', 'danger')
                return redirect(url_for('main.academics_semester', semester=semester))

            if _is_faculty_role(current_user.role):
                if selected_stream and selected_stream != lecturer_stream:
                    if lecturer_stream:
                        flash('Lecturers can create subjects only for their assigned program.', 'danger')
                        return redirect(url_for('main.academics_semester', semester=semester))
                    program_stream = selected_stream
                else:
                    program_stream = lecturer_stream or selected_stream

                # Auto-save lecturer stream on first subject creation when missing.
                if program_stream and not lecturer_stream and current_user.profile:
                    current_user.profile.program_stream = program_stream
            else:
                program_stream = selected_stream or lecturer_stream

            new_course = CourseAssignment(
                title=title,
                description=description,
                reward_coins=reward_coins,
                video_url=video_url,
                semester=semester,
                program_stream=program_stream or None,
                created_by=current_user.id,
                status='LIVE',
                approval_status='APPROVED'
            )
            db.session.add(new_course)
            db.session.commit()
            flash('Subject created successfully.', 'success')
            return redirect(url_for('main.academics_semester', semester=semester))

    if _is_faculty_role(current_user.role) or current_user.role == 'admin':
        courses_query = CourseAssignment.query.filter_by(created_by=current_user.id, semester=semester)
        if _is_faculty_role(current_user.role):
            lecturer_stream = _profile_program_stream(current_user.profile)
            if lecturer_stream:
                courses_query = courses_query.filter(
                    or_(CourseAssignment.program_stream == lecturer_stream, CourseAssignment.program_stream.is_(None))
                )
        courses = courses_query.order_by(CourseAssignment.created_at.desc()).all()
    else:
        assigned_ids = db.session.query(CourseStudentAssignment.course_id).filter_by(student_id=current_user.id).subquery()
        courses = CourseAssignment.query.filter(
            CourseAssignment.id.in_(assigned_ids),
            CourseAssignment.semester == semester,
            CourseAssignment.approval_status == 'APPROVED'
        ).order_by(CourseAssignment.created_at.desc()).all()

    return render_template(
        'academics_semester.html',
        semester=semester,
        semesters=SEMESTER_NUMBERS,
        courses=courses,
        program_streams=PROGRAM_STREAMS,
        lecturer_stream=_profile_program_stream(current_user.profile),
    )


@main.route('/academics/course/<int:course_id>', methods=['GET', 'POST'])
@login_required
def academics_course_detail(course_id):
    course = CourseAssignment.query.get_or_404(course_id)

    is_lecturer_owner = (_is_faculty_role(current_user.role) or current_user.role == 'admin') and course.created_by == current_user.id
    is_student = current_user.role == 'student'

    if not is_lecturer_owner and not is_student:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.academics_hub'))

    if is_student:
        assignment = CourseStudentAssignment.query.filter_by(course_id=course.id, student_id=current_user.id).first()
        if not assignment:
            flash('You are not assigned to this course.', 'danger')
            return redirect(url_for('main.academics_semester', semester=course.semester or 1))
        if course.approval_status != 'APPROVED':
            flash('Course is not approved yet.', 'warning')
            return redirect(url_for('main.academics_semester', semester=course.semester or 1))

        student_stream = _profile_program_stream(current_user.profile)
        student_semester = _profile_semester(current_user.profile)
        if course.program_stream and student_stream and course.program_stream != student_stream:
            flash('This subject belongs to a different program.', 'danger')
            return redirect(url_for('main.academics_hub'))
        if student_semester and (course.semester or 1) != student_semester:
            flash('This subject belongs to a different semester.', 'danger')
            return redirect(url_for('main.academics_hub'))

    if is_lecturer_owner and _is_faculty_role(current_user.role):
        lecturer_stream = _profile_program_stream(current_user.profile)
        if course.program_stream and lecturer_stream and course.program_stream != lecturer_stream:
            flash('You can only manage subjects in your assigned program.', 'danger')
            return redirect(url_for('main.academics_hub'))

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_assignment' and is_lecturer_owner:
            video_url = (request.form.get('video_url') or '').strip() or None
            reward_raw = (request.form.get('reward_coins') or '0').strip()
            try:
                reward_coins = max(0, int(reward_raw))
            except ValueError:
                reward_coins = 0

            if video_url and not _youtube_embed_url(video_url):
                flash('Enter a valid YouTube URL.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            course.video_url = video_url
            course.reward_coins = reward_coins
            db.session.commit()
            flash('Assignment settings updated.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

        if action == 'add_assignment_task' and is_lecturer_owner:
            task_title = (request.form.get('task_title') or '').strip()
            task_instructions = (request.form.get('task_instructions') or '').strip()
            task_video_url = (request.form.get('task_video_url') or '').strip() or None
            task_reward_raw = (request.form.get('task_reward_coins') or '0').strip()

            if not task_title:
                flash('Assignment title is required.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            try:
                task_reward_coins = max(0, int(task_reward_raw))
            except ValueError:
                task_reward_coins = 0

            if task_video_url and not _youtube_embed_url(task_video_url):
                flash('Enter a valid YouTube URL for assignment task.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            db.session.add(CourseTask(
                course_id=course.id,
                title=task_title,
                instructions=task_instructions,
                video_url=task_video_url,
                reward_coins=task_reward_coins,
                created_by=current_user.id,
            ))
            db.session.commit()
            flash('Assignment task added.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

        if action == 'assign_students' and is_lecturer_owner:
            student_ids = request.form.getlist('student_ids')
            if course.program_stream:
                allowed_students = _students_for_program_and_semester(course.program_stream, course.semester or 1)
            else:
                allowed_students = _students_for_semester(course.semester or 1)
            allowed_student_ids = {student.id for student in allowed_students}

            created_count = 0
            for student_id in student_ids:
                sid = int(student_id)
                if sid not in allowed_student_ids:
                    continue
                existing = CourseStudentAssignment.query.filter_by(course_id=course.id, student_id=sid).first()
                if existing:
                    continue
                db.session.add(CourseStudentAssignment(course_id=course.id, student_id=sid, assigned_by=current_user.id))
                created_count += 1
            db.session.commit()
            flash(f'{created_count} students assigned to this course.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

        if action in ['mark_attendance_manual', 'mark_attendance_face'] and is_lecturer_owner:
            attendance_date_str = request.form.get('attendance_date')
            present_student_ids = {int(sid) for sid in request.form.getlist('present_student_ids')}
            face_emotion_map = {}
            if action == 'mark_attendance_face':
                matched_csv = (request.form.get('matched_student_ids_csv') or '').strip()
                if matched_csv:
                    parsed_ids = []
                    for token in matched_csv.split(','):
                        token = token.strip()
                        if token.isdigit():
                            parsed_ids.append(int(token))
                    present_student_ids = set(parsed_ids)

                matched_emotions_raw = (request.form.get('matched_emotions_json') or '').strip()
                if matched_emotions_raw:
                    try:
                        parsed_emotions = json.loads(matched_emotions_raw)
                        if isinstance(parsed_emotions, dict):
                            for sid, emo in parsed_emotions.items():
                                sid_str = str(sid).strip()
                                if sid_str.isdigit() and isinstance(emo, str):
                                    clean_emo = emo.strip().lower()[:30]
                                    if clean_emo:
                                        face_emotion_map[int(sid_str)] = clean_emo
                    except Exception:
                        face_emotion_map = {}

            try:
                attendance_date = dt.strptime(attendance_date_str, '%Y-%m-%d').date()
            except Exception:
                flash('Invalid attendance date.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            assigned_rows = CourseStudentAssignment.query.filter_by(course_id=course.id).all()
            method = 'FACE' if action == 'mark_attendance_face' else 'MANUAL'
            rewarded_students = []

            for row in assigned_rows:
                present = row.student_id in present_student_ids
                existing_row = CourseAttendance.query.filter_by(
                    course_id=course.id,
                    student_id=row.student_id,
                    attendance_date=attendance_date
                ).first()
                if existing_row:
                    existing_row.present = present
                    existing_row.emotion_label = face_emotion_map.get(row.student_id) if present and method == 'FACE' else None
                    existing_row.mark_method = method
                    existing_row.marked_by = current_user.id
                    attendance_row = existing_row
                else:
                    attendance_row = CourseAttendance(
                        course_id=course.id,
                        student_id=row.student_id,
                        attendance_date=attendance_date,
                        present=present,
                        reward_credited=False,
                        emotion_label=face_emotion_map.get(row.student_id) if present and method == 'FACE' else None,
                        mark_method=method,
                        marked_by=current_user.id,
                    )
                    db.session.add(attendance_row)

                if present and not attendance_row.reward_credited:
                    student = User.query.get(row.student_id)
                    if student:
                        student.coins += ATTENDANCE_INSTANT_REWARD
                        attendance_row.reward_credited = True
                        rewarded_students.append(student.username)
                        tx_data = {
                            'from': 'CampusCoin System',
                            'to': student.username,
                            'amount': ATTENDANCE_INSTANT_REWARD,
                            'type': 'ATTENDANCE_INSTANT_REWARD',
                            'activity': f'Attendance present: {course.title} ({attendance_date})',
                            'timestamp': time.time()
                        }
                        get_blockchain().create_transaction(tx_data)

            if rewarded_students:
                get_blockchain().mine_pending_transactions(mining_reward_address='Blockchain Centre')

            db.session.commit()
            if method == 'FACE' and not present_student_ids:
                flash('No faces matched from scan. Attendance saved as absent for all.', 'warning')
            else:
                flash(f'Attendance saved using {method} mode.', 'success')
            if rewarded_students:
                flash(f'Instant reward: {ATTENDANCE_INSTANT_REWARD} MET credited to {len(rewarded_students)} students.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

        if action == 'complete_assignment' and is_student:
            already_done = CourseCompletion.query.filter_by(course_id=course.id, student_id=current_user.id).first()
            if already_done:
                flash('Assignment already completed.', 'warning')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            reward = max(course.reward_coins or 0, 0)
            db.session.add(CourseCompletion(course_id=course.id, student_id=current_user.id, awarded_coins=reward))
            if reward > 0:
                current_user.coins += reward
                tx_data = {
                    'from': 'CampusCoin System',
                    'to': current_user.username,
                    'amount': reward,
                    'type': 'ACADEMIC_ASSIGNMENT_REWARD',
                    'activity': f'Completed assignment: {course.title}'
                }
                get_blockchain().create_transaction(tx_data)
            db.session.commit()
            flash(f'Assignment completed. {reward} MET credited.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

        if action == 'complete_assignment_task' and is_student:
            task_id_raw = (request.form.get('task_id') or '').strip()
            if not task_id_raw.isdigit():
                flash('Invalid assignment task selected.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            task_id = int(task_id_raw)
            task = CourseTask.query.filter_by(id=task_id, course_id=course.id, is_active=True).first()
            if not task:
                flash('Assignment task not found.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            task_embed_url = _youtube_embed_url(task.video_url)
            watched_flag = (request.form.get('video_completed') or '').strip()
            if not task_embed_url:
                flash('This task must have a valid YouTube video before claiming reward.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))
            if watched_flag != '1':
                flash('Watch the full YouTube video to unlock claim.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            existing_completion = CourseTaskCompletion.query.filter_by(task_id=task.id, student_id=current_user.id).first()
            if existing_completion:
                flash('This assignment task is already completed.', 'warning')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            task_reward = max(task.reward_coins or 0, 0)
            db.session.add(CourseTaskCompletion(task_id=task.id, student_id=current_user.id, awarded_coins=task_reward))
            if task_reward > 0:
                current_user.coins += task_reward
                tx_data = {
                    'from': 'CampusCoin System',
                    'to': current_user.username,
                    'amount': task_reward,
                    'type': 'ACADEMIC_TASK_REWARD',
                    'activity': f'Completed task: {task.title} ({course.title})'
                }
                get_blockchain().create_transaction(tx_data)
            db.session.commit()
            flash(f'Task completed. {task_reward} MET credited.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

        if action == 'register_face' and is_student:
            descriptor_json = (request.form.get('descriptor_json') or '').strip()
            sample_image = request.form.get('sample_image')

            try:
                parsed = json.loads(descriptor_json)
                if not isinstance(parsed, list) or len(parsed) == 0:
                    raise ValueError('Invalid descriptor payload')
            except Exception:
                flash('Invalid face registration payload.', 'danger')
                return redirect(url_for('main.academics_course_detail', course_id=course.id))

            profile = StudentFaceProfile.query.filter_by(student_id=current_user.id).first()
            if profile:
                profile.descriptor_json = descriptor_json
                profile.sample_image = sample_image
            else:
                db.session.add(StudentFaceProfile(
                    student_id=current_user.id,
                    descriptor_json=descriptor_json,
                    sample_image=sample_image,
                ))
            db.session.commit()
            flash('Face profile registered for camera attendance.', 'success')
            return redirect(url_for('main.academics_course_detail', course_id=course.id))

    assigned_rows = CourseStudentAssignment.query.filter_by(course_id=course.id).all()
    assigned_student_ids = [row.student_id for row in assigned_rows]
    assigned_students = User.query.filter(User.id.in_(assigned_student_ids)).all() if assigned_student_ids else []
    if course.program_stream:
        semester_students = _students_for_program_and_semester(course.program_stream, course.semester or 1)
    else:
        semester_students = _students_for_semester(course.semester or 1)

    completion_rows = CourseCompletion.query.filter_by(course_id=course.id).all()
    completion_map = {row.student_id: row for row in completion_rows}

    course_tasks = CourseTask.query.filter_by(course_id=course.id, is_active=True).order_by(CourseTask.created_at.desc()).all()
    task_embed_map = {
        task.id: _youtube_embed_url(task.video_url)
        for task in course_tasks
        if task.video_url
    }
    task_completion_map = {}
    if is_student and course_tasks:
        student_task_completions = CourseTaskCompletion.query.filter(
            CourseTaskCompletion.student_id == current_user.id,
            CourseTaskCompletion.task_id.in_([task.id for task in course_tasks])
        ).all()
        task_completion_map = {row.task_id: row for row in student_task_completions}

    attendance_stats = {}
    for student in assigned_students:
        attendance_stats[student.id] = _course_attendance_summary(course.id, student.id)

    student_name_map = {
        student.id: (student.profile.full_name if student.profile else student.username)
        for student in assigned_students
    }

    face_profiles = StudentFaceProfile.query.filter(StudentFaceProfile.student_id.in_(assigned_student_ids)).all() if assigned_student_ids else []
    face_profile_map = {row.student_id: row for row in face_profiles}
    face_descriptor_map = {}
    for row in face_profiles:
        try:
            parsed = json.loads(row.descriptor_json)
            if isinstance(parsed, list) and parsed:
                face_descriptor_map[row.student_id] = parsed
        except Exception:
            continue

    student_completion = None
    student_attendance = None
    if is_student:
        student_completion = completion_map.get(current_user.id)
        student_attendance = _course_attendance_summary(course.id, current_user.id)
    student_face_profile = StudentFaceProfile.query.filter_by(student_id=current_user.id).first() if is_student else None

    embed_video_url = _youtube_embed_url(course.video_url)

    return render_template(
        'academics_course_detail.html',
        course=course,
        embed_video_url=embed_video_url,
        is_lecturer_owner=is_lecturer_owner,
        semester_students=semester_students,
        assigned_students=assigned_students,
        attendance_stats=attendance_stats,
        student_name_map=student_name_map,
        completion_map=completion_map,
        course_tasks=course_tasks,
        task_embed_map=task_embed_map,
        task_completion_map=task_completion_map,
        face_profile_map=face_profile_map,
        face_descriptor_map=face_descriptor_map,
        student_completion=student_completion,
        student_attendance=student_attendance,
        student_face_profile=student_face_profile,
        today=dt.utcnow().strftime('%Y-%m-%d'),
        attendance_contract=ATTENDANCE_REWARD_CONTRACT,
    )


@main.route('/academics/attendance', methods=['GET', 'POST'])
@login_required
def academics_attendance_overview():
    if current_user.role != 'student':
        flash('Only students can access attendance overview.', 'danger')
        return redirect(url_for('main.academics_hub'))

    if request.method == 'POST' and request.form.get('action') == 'register_face':
        descriptor_json = (request.form.get('descriptor_json') or '').strip()
        sample_image = request.form.get('sample_image')
        try:
            parsed = json.loads(descriptor_json)
            if not isinstance(parsed, list) or len(parsed) == 0:
                raise ValueError('Invalid descriptor payload')
        except Exception:
            flash('Invalid face registration payload.', 'danger')
            return redirect(url_for('main.academics_attendance_overview'))

        profile = StudentFaceProfile.query.filter_by(student_id=current_user.id).first()
        if profile:
            profile.descriptor_json = descriptor_json
            profile.sample_image = sample_image
        else:
            db.session.add(StudentFaceProfile(
                student_id=current_user.id,
                descriptor_json=descriptor_json,
                sample_image=sample_image,
            ))
        db.session.commit()
        flash('Face profile saved for attendance.', 'success')
        return redirect(url_for('main.academics_attendance_overview'))

    assigned_ids = db.session.query(CourseStudentAssignment.course_id).filter_by(student_id=current_user.id).subquery()
    courses = CourseAssignment.query.filter(
        CourseAssignment.id.in_(assigned_ids),
        CourseAssignment.approval_status == 'APPROVED'
    ).order_by(CourseAssignment.semester.asc(), CourseAssignment.title.asc()).all()

    attendance_rows = []
    for course in courses:
        stat = _course_attendance_summary(course.id, current_user.id)
        attendance_rows.append({'course': course, 'stat': stat})

    face_profile = StudentFaceProfile.query.filter_by(student_id=current_user.id).first()
    return render_template('academics_attendance.html', attendance_rows=attendance_rows, face_profile=face_profile)


@main.route('/academics/assignments', methods=['GET'])
@login_required
def academics_assignments_overview():
    if current_user.role != 'student':
        flash('Only students can access assignments overview.', 'danger')
        return redirect(url_for('main.academics_hub'))

    assigned_ids = db.session.query(CourseStudentAssignment.course_id).filter_by(student_id=current_user.id).subquery()
    courses = CourseAssignment.query.filter(
        CourseAssignment.id.in_(assigned_ids),
        CourseAssignment.approval_status == 'APPROVED'
    ).order_by(CourseAssignment.semester.asc(), CourseAssignment.title.asc()).all()

    course_ids = [course.id for course in courses]
    tasks = CourseTask.query.filter(CourseTask.course_id.in_(course_ids), CourseTask.is_active == True).all() if course_ids else []

    tasks_by_course = {}
    task_ids = []
    for task in tasks:
        tasks_by_course.setdefault(task.course_id, []).append(task)
        task_ids.append(task.id)

    completion_rows = CourseTaskCompletion.query.filter(
        CourseTaskCompletion.student_id == current_user.id,
        CourseTaskCompletion.task_id.in_(task_ids)
    ).all() if task_ids else []
    completed_task_ids = {row.task_id for row in completion_rows}

    return render_template(
        'academics_assignments.html',
        courses=courses,
        tasks_by_course=tasks_by_course,
        completed_task_ids=completed_task_ids,
    )


def _delete_user_with_dependencies(user):
    """Delete user and linked rows used across bank/academics flows."""
    from models import CoinRequest, Payment, SettlementRequest

    TransactionRequest.query.filter(
        or_(TransactionRequest.lecturer_id == user.id, TransactionRequest.student_id == user.id)
    ).delete(synchronize_session=False)

    RewardRequest.query.filter(
        or_(RewardRequest.user_id == user.id, RewardRequest.approved_by == user.id)
    ).delete(synchronize_session=False)

    CourseCompletion.query.filter_by(student_id=user.id).delete(synchronize_session=False)
    CourseTaskCompletion.query.filter_by(student_id=user.id).delete(synchronize_session=False)
    CourseAttendance.query.filter(
        or_(CourseAttendance.student_id == user.id, CourseAttendance.marked_by == user.id)
    ).delete(synchronize_session=False)
    CourseStudentAssignment.query.filter(
        or_(CourseStudentAssignment.student_id == user.id, CourseStudentAssignment.assigned_by == user.id)
    ).delete(synchronize_session=False)

    created_courses = CourseAssignment.query.filter_by(created_by=user.id).all()
    for course in created_courses:
        CourseCompletion.query.filter_by(course_id=course.id).delete(synchronize_session=False)
        course_task_ids = [row.id for row in CourseTask.query.filter_by(course_id=course.id).all()]
        if course_task_ids:
            CourseTaskCompletion.query.filter(CourseTaskCompletion.task_id.in_(course_task_ids)).delete(synchronize_session=False)
        CourseTask.query.filter_by(course_id=course.id).delete(synchronize_session=False)
        CourseAttendance.query.filter_by(course_id=course.id).delete(synchronize_session=False)
        CourseStudentAssignment.query.filter_by(course_id=course.id).delete(synchronize_session=False)
        db.session.delete(course)

    AttendanceRecord.query.filter_by(marked_by=user.id).delete(synchronize_session=False)
    AttendanceRewardRequest.query.filter(
        or_(AttendanceRewardRequest.student_id == user.id,
            AttendanceRewardRequest.lecturer_id == user.id,
            AttendanceRewardRequest.approved_by == user.id)
    ).delete(synchronize_session=False)
    AttendanceEnrollment.query.filter(
        or_(AttendanceEnrollment.student_id == user.id, AttendanceEnrollment.lecturer_id == user.id)
    ).delete(synchronize_session=False)

    StudentFaceProfile.query.filter_by(student_id=user.id).delete(synchronize_session=False)

    CoinRequest.query.filter(
        or_(CoinRequest.requester_id == user.id, CoinRequest.approved_by == user.id)
    ).delete(synchronize_session=False)
    Competition.query.filter(
        or_(Competition.created_by == user.id, Competition.approved_by == user.id)
    ).delete(synchronize_session=False)
    NFT.query.filter(
        or_(NFT.owner_id == user.id, NFT.minted_by == user.id)
    ).delete(synchronize_session=False)
    SettlementRequest.query.filter_by(merchant_id=user.id).delete(synchronize_session=False)
    Payment.query.filter_by(user_id=user.id).delete(synchronize_session=False)
    AuditLog.query.filter_by(user_id=user.id).delete(synchronize_session=False)

    if user.profile:
        db.session.delete(user.profile)
    db.session.delete(user)


def _get_attendance_reward_for_percentage(percentage):
    if percentage >= ATTENDANCE_REWARD_CONTRACT['A90']['min_percentage']:
        return 'A90', ATTENDANCE_REWARD_CONTRACT['A90']['coins']
    if percentage >= ATTENDANCE_REWARD_CONTRACT['B80']['min_percentage']:
        return 'B80', ATTENDANCE_REWARD_CONTRACT['B80']['coins']
    return 'BELOW_80', ATTENDANCE_REWARD_CONTRACT['BELOW_80']['coins']


def _attendance_summary(enrollment_id):
    rows = AttendanceRecord.query.filter_by(enrollment_id=enrollment_id).all()
    total_classes = len(rows)
    present_count = len([r for r in rows if r.present])
    percentage = round((present_count / total_classes) * 100, 2) if total_classes > 0 else 0.0
    tier, eligible_coins = _get_attendance_reward_for_percentage(percentage)
    return {
        'total_classes': total_classes,
        'present_count': present_count,
        'percentage': percentage,
        'tier': tier,
        'eligible_coins': eligible_coins,
    }


def _ensure_attendance_seed_data():
    subjects = AttendanceSubject.query.all()
    if not subjects:
        default_subjects = [
            ('Data Structures', 'CS201', 'B.Tech CSE'),
            ('Database Systems', 'CS202', 'B.Tech CSE'),
            ('Operating Systems', 'CS203', 'B.Tech CSE'),
            ('Computer Networks', 'CS204', 'B.Tech CSE'),
            ('Software Engineering', 'CS205', 'B.Tech CSE'),
            ('Artificial Intelligence', 'CS206', 'B.Tech CSE'),
        ]
        for name, code, course_name in default_subjects:
            db.session.add(AttendanceSubject(name=name, code=code, course_name=course_name))
        db.session.commit()
        subjects = AttendanceSubject.query.all()

    lecturers = User.query.filter_by(role='lecturer', is_approved=True).all()
    students = User.query.filter_by(role='student', is_approved=True).all()
    if not lecturers or not students:
        return

    changed = False
    for student in students:
        existing = AttendanceEnrollment.query.filter_by(student_id=student.id).count()
        if existing > 0:
            continue

        assign_count = min(3, len(subjects))
        for subject in random.sample(subjects, assign_count):
            lecturer = random.choice(lecturers)
            enrollment = AttendanceEnrollment(
                student_id=student.id,
                lecturer_id=lecturer.id,
                subject_id=subject.id
            )
            db.session.add(enrollment)
            changed = True

    if changed:
        db.session.commit()


@main.route('/attendance/student', methods=['GET', 'POST'])
@login_required
def attendance_student_dashboard():
    return redirect(url_for('main.academics_hub'))


@main.route('/attendance/lecturer', methods=['GET', 'POST'])
@login_required
def attendance_lecturer_dashboard():
    return redirect(url_for('main.academics_hub'))


@main.route('/bank/approve-attendance-reward/<int:request_id>', methods=['POST'])
@login_required
def approve_attendance_reward(request_id):
    if current_user.role != 'bank':
        flash('Only bank can approve attendance rewards.', 'danger')
        return redirect(url_for('main.index'))

    req = AttendanceRewardRequest.query.get_or_404(request_id)
    action = request.form.get('action')
    notes = request.form.get('notes', '')

    if req.status != 'PENDING':
        flash('This attendance reward request is already processed.', 'warning')
        return redirect(url_for('main.bank_dashboard', tab='approvals'))

    if action == 'approve':
        coins = max(req.requested_coins or 0, 0)
        if current_user.coins < coins:
            flash('Insufficient Blockchain Centre reserve for this payout.', 'danger')
            return redirect(url_for('main.bank_dashboard', tab='approvals'))

        student = User.query.get(req.student_id)
        if not student:
            flash('Student account not found.', 'danger')
            return redirect(url_for('main.bank_dashboard', tab='approvals'))

        current_user.coins -= coins
        student.coins += coins

        req.status = 'APPROVED'
        req.approved_by = current_user.id
        req.approved_at = dt.utcnow()
        req.approval_notes = notes

        tx_data = {
            "from": "Blockchain Centre",
            "to": student.username,
            "amount": coins,
            "type": "ATTENDANCE_REWARD",
            "activity": f"Attendance tier {req.tier} ({req.attendance_percentage}%)",
            "timestamp": time.time()
        }
        get_blockchain().create_transaction(tx_data)
        get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")

        db.session.commit()
        flash(f'Attendance reward approved. {coins} MET transferred to {student.username}.', 'success')

    elif action == 'reject':
        req.status = 'REJECTED'
        req.approved_by = current_user.id
        req.approved_at = dt.utcnow()
        req.approval_notes = notes
        db.session.commit()
        flash('Attendance reward request rejected.', 'info')

    return redirect(url_for('main.bank_dashboard', tab='approvals'))


def serialize_chain(chain):
    """Convert a list of Block objects to JSON-serialisable dicts."""
    if not chain:
        return []
    out = []
    for b in chain:
        if hasattr(b, 'to_dict'):
            out.append(b.to_dict())
        elif isinstance(b, dict):
            out.append(b)
        else:
            out.append({
                "index":         getattr(b, 'index', 0),
                "timestamp":     getattr(b, 'timestamp', 0),
                "transactions":  getattr(b, 'transactions', []),
                "previous_hash": getattr(b, 'previous_hash', ''),
                "nonce":         getattr(b, 'nonce', 0),
                "hash":          getattr(b, 'hash', ''),
            })
    return out

@main.route('/bank', methods=['GET', 'POST'])
@login_required
def bank_dashboard():
    if current_user.role != 'bank':
        flash('Access Restricted: Blockchain Centre Only.', 'danger')
        return redirect(url_for('main.index'))

    from models import CoinRequest, Competition, AttendanceRewardRequest
    
    pending_settlements = []
    pending_users = []
    pending_requests = []
    pending_coin_requests = []
    pending_competitions = []
    pending_courses = []
    pending_attendance_rewards = []
    managed_accounts = []
    smart_contract = {}
    
    try:
        if request.method == 'POST':
            action = request.form.get('action')
            
            # Action: Mint to Reserve (Central Bank Authority)
            if action == 'mint_reserve':
                amount = int(request.form.get('amount'))
                purpose = request.form.get('purpose', 'Reserve Expansion')
                
                # Create blockchain transaction showing mint
                tx_data = { 
                    "to": current_user.username, 
                    "from": "MINT", 
                    "amount": amount, 
                    "type": "MINT_TO_RESERVE",
                    "purpose": purpose,
                    "timestamp": time.time() 
                }
                get_blockchain().create_transaction(tx_data)
                get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
                
                # Increase bank reserve
                current_user.coins += amount
                db.session.commit()
                
                flash(f'✅ Successfully minted {amount} MET to reserve. Purpose: {purpose}', 'success')
                return redirect(url_for('main.bank_dashboard'))

        # Query database
        print("Fetching pending users...")
        pending_users = User.query.filter_by(is_approved=False).all()
        pending_users = [u for u in pending_users if u.role != 'bank']
        
        print("Fetching managed accounts...")
        managed_accounts = User.query.filter(User.role.in_(['student', 'lecturer', 'merchant'])).all()
        
        print("Fetching pending requests...")
        pending_requests = TransactionRequest.query.filter_by(status='PENDING').all()

        print("Fetching pending approval queues...")
        pending_coin_requests = CoinRequest.query.filter_by(status='PENDING').order_by(CoinRequest.requested_at.desc()).all()
        pending_competitions = Competition.query.filter_by(approval_status='PENDING').order_by(Competition.created_at.desc()).all()
        pending_courses = []
        pending_attendance_rewards = AttendanceRewardRequest.query.filter_by(status='PENDING').order_by(AttendanceRewardRequest.created_at.desc()).all()
        
        # Fetch Pending Settlement Requests from Merchants
        print("Fetching pending settlements...")
        try:
            from models import SettlementRequest
            pending_settlements = SettlementRequest.query.filter_by(status='PENDING').all()
            print(f"Found {len(pending_settlements)} pending settlements")
        except Exception as e:
            print(f"SettlementRequest table not found (expected): {e}")
            pending_settlements = []

        # 📊 SMART CONTRACT DATA
        print("Calculating smart contract data...")
        bank_reserve = current_user.coins
        all_users = User.query.all()
        
        circulating_supply = sum(user.coins for user in all_users if user.role != 'bank')
        total_supply = bank_reserve + circulating_supply
        
        print("Getting blockchain data...")
        blockchain = get_blockchain()
        total_transactions = sum(len(block.transactions) for block in blockchain.chain)
        
        student_count = len([u for u in all_users if u.role == 'student'])
        lecturer_count = len([u for u in all_users if u.role == 'lecturer'])
        merchant_count = len([u for u in all_users if u.role == 'merchant'])
        
        smart_contract = {
            'bank_reserve': bank_reserve,
            'circulating_supply': circulating_supply,
            'total_supply': total_supply,
            'total_transactions': total_transactions,
            'total_users': len(all_users) - 1,
            'students': student_count,
            'lecturers': lecturer_count,
            'merchants': merchant_count,
            'blockchain_height': len(blockchain.chain),
            'reserve_percentage': round((bank_reserve / total_supply * 100) if total_supply > 0 else 100, 2),
            'attendance_tier_90': ATTENDANCE_REWARD_CONTRACT['A90']['coins'],
            'attendance_tier_80': ATTENDANCE_REWARD_CONTRACT['B80']['coins'],
            'attendance_tier_below': ATTENDANCE_REWARD_CONTRACT['BELOW_80']['coins'],
        }
        
        # Force refresh current_user from database to get updated coin balance
        db.session.refresh(current_user)
        
        print("Rendering template...")
        return render_template(
            'bank_dashboard.html',
            name=current_user.username,
            blockchain=serialize_chain(blockchain.chain),
            pending_users=pending_users,
            pending_requests=pending_requests,
            pending_coin_requests=pending_coin_requests,
            pending_competitions=pending_competitions,
            pending_courses=pending_courses,
            pending_attendance_rewards=pending_attendance_rewards,
            pending_settlements=pending_settlements,
            managed_accounts=managed_accounts,
            smart_contract=smart_contract
        )
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"=== BANK DASHBOARD ERROR ===")
        print(f"Error: {e}")
        print(f"Traceback:\n{error_details}")
        print(f"===========================")
        
        # Try to provide more context
        try:
            print(f"Current user: {current_user.username if current_user else 'None'}")
            print(f"Current user role: {current_user.role if current_user else 'None'}")
        except:
            pass
            
        flash(f'Bank dashboard error: {str(e)}. Please contact administrator.', 'danger')
        return redirect(url_for('main.index'))

@main.route('/bank/approve/<int:user_id>')
@login_required
def approve_user(user_id):
    if current_user.role != 'bank': return redirect(url_for('main.index')) 
    user = User.query.get(user_id)
    if user:
        user.is_approved = True
        db.session.commit()
        flash(f'User {user.username} approved.', 'success')
        
        # Send WhatsApp confirmation (non-blocking)
        try:
            if user.profile and user.profile.mobile_number:
                whatsapp_service.send_approval_confirmation({
                    'name': user.profile.full_name or user.username,
                    'username': user.username,
                    'mobile': user.profile.mobile_number,
                    'role': user.role
                })
        except Exception as whatsapp_error:
            print(f"⚠️ WhatsApp notification failed (non-blocking): {whatsapp_error}")
    
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/reject/<int:user_id>')
@login_required
def reject_user(user_id):
    if current_user.role != 'bank': return redirect(url_for('main.index'))
    user = User.query.get(user_id)
    if user:
        try:
            username = user.username
            _delete_user_with_dependencies(user)
            db.session.commit()
            flash(f'User {username} has been rejected and removed.', 'warning')
        except Exception as exc:
            db.session.rollback()
            print(f'Reject user error: {exc}')
            flash('Could not reject account due to linked records.', 'danger')
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/account/<int:user_id>/update', methods=['POST'])
@login_required
def update_account(user_id):
    if current_user.role != 'bank':
        return redirect(url_for('main.index'))

    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('main.bank_dashboard'))

    profile = user.profile
    if not profile:
        profile = UserProfile(user_id=user.id, full_name=user.username, mobile_number='0000000000', email=f"{user.username.lower().replace(' ', '')}@campus.edu")
        db.session.add(profile)

    profile.full_name = request.form.get('full_name', profile.full_name)
    profile.register_number = request.form.get('register_number') or None
    profile.course = request.form.get('course') or None
    profile.department = request.form.get('department') or None
    profile.employee_id = request.form.get('employee_id') or None
    profile.program_stream = _normalize_program_stream(request.form.get('program_stream')) or None

    semester_raw = request.form.get('semester')
    try:
        semester_val = int(semester_raw) if semester_raw else None
    except ValueError:
        semester_val = None
    profile.semester = semester_val if semester_val in SEMESTER_NUMBERS else None

    profile.shop_name = request.form.get('shop_name') or None
    profile.owner_name = request.form.get('owner_name') or None
    profile.mobile_number = request.form.get('mobile_number', profile.mobile_number)
    profile.email = request.form.get('email', profile.email)

    if user.role == 'lecturer' and profile.program_stream:
        CourseAssignment.query.filter_by(created_by=user.id).update(
            {'program_stream': profile.program_stream},
            synchronize_session=False
        )

    db.session.commit()
    flash(f'Account details updated for {user.username}.', 'success')
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/account/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_account(user_id):
    if current_user.role != 'bank':
        return redirect(url_for('main.index'))

    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('main.bank_dashboard'))

    if user.role == 'bank':
        flash('Blockchain Centre account cannot be deleted.', 'danger')
        return redirect(url_for('main.bank_dashboard'))

    if user.username in ['Chirag Modi', 'Blockchain Centre']:
        flash('Protected account cannot be deleted.', 'danger')
        return redirect(url_for('main.bank_dashboard'))

    try:
        _delete_user_with_dependencies(user)
        db.session.commit()
        flash('Account deleted successfully.', 'success')
    except IntegrityError:
        db.session.rollback()
        flash('Account deletion blocked by linked records. Retry after clearing pending references.', 'danger')
    except Exception as exc:
        db.session.rollback()
        print(f'Account delete error: {exc}')
        flash('Could not delete this account due to linked data.', 'danger')
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/approve-request/<int:request_id>')
@login_required
def bank_approve_request(request_id):
    if current_user.role != 'bank': return redirect(url_for('main.index'))
    
    req = TransactionRequest.query.get(request_id)
    if req and req.status == 'PENDING':
        # Execute the transfer immediately
        tx_data = {
            "to": req.student.username,
            "from": "Blockchain Centre",
            "amount": req.amount,
            "type": "LECTURER_REWARD",
            "reason": req.reason,
            "lecturer": req.lecturer.username,
            "timestamp": time.time()
        }
        get_blockchain().create_transaction(tx_data)
        get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
        
        # Credit coins to student
        req.student.coins += req.amount
        
        # Mark as completed
        req.status = 'APPROVED'
        db.session.commit()
        flash(f'Approved & Released: {req.amount} MET to {req.student.username}', 'success')
        
        # Send WhatsApp notification to student (non-blocking)
        try:
            if req.student.profile and req.student.profile.mobile_number:
                whatsapp_service.send_lecturer_reward_notification({
                    'name': req.student.profile.full_name or req.student.username,
                    'mobile': req.student.profile.mobile_number,
                    'amount': req.amount,
                    'reason': req.reason,
                    'new_balance': req.student.coins
                })
        except Exception as whatsapp_error:
            print(f"⚠️ WhatsApp notification failed (non-blocking): {whatsapp_error}")
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/reject-request/<int:request_id>')
@login_required
def bank_reject_request(request_id):
    if current_user.role != 'bank': return redirect(url_for('main.bank_dashboard'))
    
    req = TransactionRequest.query.get(request_id)
    if req and req.status == 'PENDING':
        req.status = 'REJECTED'
        db.session.commit()
        flash(f'Rejected: {req.amount} MET request from {req.lecturer.username} for {req.student.username}', 'warning')
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/approve-settlement/<int:settlement_id>')
@login_required
def bank_approve_settlement(settlement_id):
    if current_user.role != 'bank': return redirect(url_for('main.index'))
    
    try:
        from models import SettlementRequest
        settlement = SettlementRequest.query.get(settlement_id)
    except Exception as e:
        flash('Settlement feature not available yet.', 'danger')
        return redirect(url_for('main.bank_dashboard'))
    
    if not settlement:
        flash('Settlement request not found.', 'danger')
        return redirect(url_for('main.bank_dashboard'))
    
    if settlement and settlement.status == 'PENDING':
        merchant = settlement.merchant
        
        # Check if merchant has enough coins
        if merchant.coins < settlement.amount:
            flash(f'Error: Merchant {merchant.username} has insufficient balance.', 'danger')
            return redirect(url_for('main.bank_dashboard'))
        
        # Create blockchain transaction for settlement (coins recycled back to bank)
        tx_data = {
            "to": "Blockchain Centre",
            "from": merchant.username,
            "amount": settlement.amount,
            "type": "SETTLEMENT",
            "notes": settlement.notes or "Merchant settlement - coins recycled",
            "timestamp": time.time()
        }
        get_blockchain().create_transaction(tx_data)
        get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
        
        # Transfer coins from merchant to bank (recycling)
        merchant.coins -= settlement.amount
        current_user.coins += settlement.amount
        
        # Mark settlement as approved
        settlement.status = 'APPROVED'
        settlement.processed_at = dt.utcnow()
        
        db.session.commit()
        flash(f'✅ Settlement Approved: {settlement.amount} MET recycled from {merchant.username} back to reserve.', 'success')
    
    return redirect(url_for('main.bank_dashboard'))

@main.route('/bank/reject-settlement/<int:settlement_id>')
@login_required
def bank_reject_settlement(settlement_id):
    if current_user.role != 'bank': return redirect(url_for('main.index'))
    
    try:
        from models import SettlementRequest
        settlement = SettlementRequest.query.get(settlement_id)
    except Exception as e:
        flash('Settlement feature not available yet.', 'danger')
        return redirect(url_for('main.bank_dashboard'))
    
    if not settlement:
        flash('Settlement request not found.', 'danger')
        return redirect(url_for('main.bank_dashboard'))
    
    if settlement and settlement.status == 'PENDING':
        settlement.status = 'REJECTED'
        settlement.processed_at = dt.utcnow()
        db.session.commit()
        flash(f'❌ Settlement Rejected: {settlement.amount} MET request from {settlement.merchant.username}', 'warning')
    
    return redirect(url_for('main.bank_dashboard'))

@main.route('/lecturer', methods=['GET', 'POST'])
@login_required
def lecturer_dashboard():
    if current_user.role != 'lecturer':
        flash('Access Denied.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        if request.method == 'POST':
            action = request.form.get('action', 'reward')  # Default to request approval flow
            
            if action == 'approve_reward_request':
                try:
                    request_id = request.form.get('request_id')
                    reward_req = RewardRequest.query.get(request_id)
                    if not reward_req:
                        flash('Request not found', 'danger')
                    elif reward_req.status != 'PENDING':
                        flash('Request already processed', 'warning')
                    else:
                        bank = User.query.filter_by(role='bank').first()
                        if not bank or bank.coins < reward_req.token_amount:
                            flash('Insufficient funds in Blockchain Centre reserve', 'danger')
                        else:
                            tx_data = {"to": reward_req.user.username, "from": "Blockchain Centre",
                                       "amount": reward_req.token_amount, "type": "REWARD_APPROVED",
                                       "activity": reward_req.activity_type, "approved_by": current_user.username,
                                       "timestamp": time.time()}
                            get_blockchain().create_transaction(tx_data)
                            get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
                            bank.coins -= reward_req.token_amount
                            reward_req.user.coins += reward_req.token_amount
                            reward_req.status = 'APPROVED'
                            reward_req.approved_by = current_user.id
                            reward_req.approved_at = datetime.utcnow()
                            db.session.commit()
                            flash(f'✅ Approved! {reward_req.token_amount} MET transferred to {reward_req.user.username}', 'success')
                except Exception as e:
                    db.session.rollback()
                    print(f"⚠️ Reward approval error: {e}")
                    flash('Error approving request.', 'danger')
            
            elif action == 'reject_reward_request':
                try:
                    request_id = request.form.get('request_id')
                    reward_req = RewardRequest.query.get(request_id)
                    if not reward_req:
                        flash('Request not found', 'danger')
                    elif reward_req.status != 'PENDING':
                        flash('Request already processed', 'warning')
                    else:
                        reward_req.status = 'REJECTED'
                        reward_req.approved_by = current_user.id
                        reward_req.approved_at = datetime.utcnow()
                        reward_req.rejection_reason = 'Rejected by Faculty'
                        db.session.commit()
                        flash(f'Request from {reward_req.user.username} rejected.', 'info')
                except Exception as e:
                    db.session.rollback()
                    print(f"⚠️ Reward rejection error: {e}")
                    flash('Error rejecting request.', 'danger')
            
            else:
                recipient = request.form.get('recipient')
                amount_str = request.form.get('amount')
                amount = int(amount_str) if amount_str and amount_str.strip() else 0
                reason = request.form.get('reason', '')
            
                if action == 'pay':
                    # Pay any user (merchant, student, etc.)
                    if amount <= 0:
                        flash('Amount must be greater than zero.', 'danger')
                    elif current_user.coins < amount:
                        flash(f'Insufficient balance. You have {current_user.coins} MET.', 'danger')
                    else:
                        recipient_user = User.query.filter_by(username=recipient).first()
                        if not recipient_user:
                            flash('User not found.', 'danger')
                        else:
                            tx_data = {"to": recipient, "from": current_user.username,
                                       "amount": amount, "type": "PAYMENT", "timestamp": time.time()}
                            get_blockchain().create_transaction(tx_data)
                            get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
                            current_user.coins -= amount
                            recipient_user.coins += amount
                            db.session.commit()
                            flash(f'Successfully paid {amount} MET to {recipient}!', 'success')
                            try:
                                if recipient_user.role == 'merchant' and recipient_user.profile and recipient_user.profile.mobile_number:
                                    whatsapp_service.send_merchant_payment_notification({
                                        'merchant_name': recipient_user.profile.full_name or recipient_user.username,
                                        'mobile': recipient_user.profile.mobile_number,
                                        'amount': amount,
                                        'customer_name': current_user.profile.full_name if current_user.profile else current_user.username,
                                        'new_balance': recipient_user.coins,
                                        'transaction_id': f'TXN{int(time.time())}'
                                    })
                            except Exception as whatsapp_error:
                                print(f"⚠️ WhatsApp notification failed: {whatsapp_error}")
                else:
                    student = User.query.filter_by(username=recipient).first()
                    if not student:
                        flash('Student not found.', 'danger')
                    elif student.role != 'student':
                        flash('Recipient must be a student.', 'danger')
                    elif action == 'reward_direct':
                        if current_user.coins < amount:
                            flash(f'Insufficient balance. You have {current_user.coins} MET.', 'danger')
                        else:
                            tx_data = {"to": student.username, "from": current_user.username,
                                       "amount": amount, "type": "LECTURER_REWARD",
                                       "reason": reason, "lecturer": current_user.username, "timestamp": time.time()}
                            get_blockchain().create_transaction(tx_data)
                            get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
                            current_user.coins -= amount
                            student.coins += amount
                            db.session.commit()
                            flash(f'Successfully rewarded {amount} MET to {student.username}!', 'success')
                    else:
                        # Create Request for Blockchain Centre approval
                        new_req = TransactionRequest(
                            lecturer_id=current_user.id,
                            student_id=student.id,
                            amount=amount,
                            reason=reason,
                            status='PENDING'
                        )
                        db.session.add(new_req)
                        db.session.commit()
                        flash(f'Request for {amount} MET submitted to Blockchain Centre for approval.', 'info')

        # Force refresh current_user from database to get updated coin balance
        db.session.refresh(current_user)
        
        # Show all pending reward requests to any logged-in Faculty member
        pending_reward_requests = []
        try:
            pending_reward_requests = RewardRequest.query.filter_by(status='PENDING').order_by(RewardRequest.submitted_at.desc()).all()
        except Exception as e:
            print(f"RewardRequest query error: {e}")  # Table might not exist yet

        # Load this lecturer's competitions
        my_competitions = []
        try:
            from models import Competition
            my_competitions = Competition.query.filter_by(created_by=current_user.id).order_by(Competition.created_at.desc()).all()
        except Exception as e:
            print(f"Competition query error: {e}")

        merchants = User.query.filter_by(role='merchant', is_approved=True).all()
        return render_template('lecturer_dashboard.html', 
                             name=current_user.username, 
                             coins=current_user.coins, 
                             blockchain=get_blockchain().chain, 
                             merchants=merchants,
                             pending_reward_requests=pending_reward_requests,
                             my_competitions=my_competitions)
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"=== LECTURER DASHBOARD ERROR ===")
        print(f"Error: {e}")
        print(f"Traceback:\n{error_details}")
        print(f"============================")
        flash(f'Lecturer dashboard error: {str(e)}. Please contact administrator.', 'danger')
        return redirect(url_for('main.index'))

@main.route('/merchant')
@login_required
def merchant_dashboard():
    if current_user.role != 'merchant':
        flash('Access Denied.', 'danger')
        return redirect(url_for('main.index'))
    
    # Fetch settlement requests with error handling
    try:
        from models import SettlementRequest
        settlement_requests = SettlementRequest.query.filter_by(merchant_id=current_user.id).order_by(SettlementRequest.timestamp.desc()).all()
    except Exception as e:
        # Table doesn't exist yet - graceful degradation
        settlement_requests = []
        print(f"SettlementRequest table not found: {e}")
    
    # Force refresh current_user from database to get updated coin balance
    db.session.refresh(current_user)
    
    return render_template('merchant_dashboard.html', name=current_user.username, coins=current_user.coins, blockchain=get_blockchain().chain, settlement_requests=settlement_requests)

@main.route('/settlement', methods=['GET'])
@login_required
def settlement_page():
    if current_user.role != 'merchant':
        return redirect(url_for('main.index'))
    settlement_requests = []
    try:
        from models import SettlementRequest
        settlement_requests = SettlementRequest.query.filter_by(merchant_id=current_user.id).order_by(SettlementRequest.timestamp.desc()).all()
    except Exception as e:
        print(f"SettlementRequest table not found: {e}")
    return render_template('settlement.html', coins=current_user.coins, settlement_requests=settlement_requests)

@main.route('/merchant/settlement', methods=['POST'])
@login_required
def merchant_settlement():
    if current_user.role != 'merchant':
        flash('Access Denied.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        from models import SettlementRequest
    except Exception as e:
        flash('Settlement feature not available yet. Please contact administrator.', 'danger')
        return redirect(url_for('main.merchant_dashboard'))
    
    amount = int(request.form.get('amount'))
    notes = request.form.get('notes', '')
    
    if amount <= 0 or amount > current_user.coins:
        flash('Invalid settlement amount.', 'danger')
        return redirect(url_for('main.merchant_dashboard'))
    
    # Create settlement request
    new_request = SettlementRequest(
        merchant_id=current_user.id,
        amount=amount,
        notes=notes,
        status='PENDING'
    )
    
    db.session.add(new_request)
    db.session.commit()
    
    flash(f'Settlement request for {amount} MET submitted to Blockchain Centre for approval.', 'success')
    return redirect(url_for('main.merchant_dashboard'))

@main.route('/admin', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    # Keep old admin route for backward compatibility or redirect to Bank
    if current_user.role == 'bank':
         return redirect(url_for('main.bank_dashboard'))
         
    if current_user.role != 'admin':
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('main.student_dashboard'))
    
    return render_template('admin.html', chain=get_blockchain().chain, stats=net_sim.get_network_stats(), pending=get_blockchain().pending_transactions)



@main.route('/verify-chain')
def verify_chain():
    is_valid = get_blockchain().is_chain_valid()
    return f"Blockchain Integrity: {'VALID' if is_valid else 'COMPROMISED'}"

# ==================== NFT & COMPETITION ROUTES ====================

import uuid
import json as json_lib

def generate_nft_token_id():
    """Generate a unique token ID for NFT"""
    return f"NFT-{uuid.uuid4().hex[:16].upper()}"

def mint_nft_to_blockchain(nft_data):
    """Record NFT minting on the blockchain"""
    tx_data = {
        "type": "NFT_MINT",
        "token_id": nft_data['token_id'],
        "owner": nft_data['owner'],
        "title": nft_data['title'],
        "minted_by": nft_data['minted_by'],
        "timestamp": time.time()
    }
    get_blockchain().create_transaction(tx_data)
    block = get_blockchain().mine_pending_transactions(mining_reward_address="NFT Minting System")
    return block.hash

@main.route('/my-nfts')
@login_required
def view_nfts():
    """View user's NFT collection"""
    try:
        from models import NFT
        
        user_nfts = NFT.query.filter_by(owner_id=current_user.id).order_by(NFT.minted_at.desc()).all()
        
        return render_template('nft_collection.html', nfts=user_nfts)
    except Exception as e:
        print(f"Error loading NFTs: {e}")
        flash('NFT collection is being loaded. Please try again in a moment.', 'info')
        return redirect(url_for('main.student_dashboard'))

# Competitions route removed - using NFT collection page instead

# ============== UNIVERSAL TRANSFER SYSTEM ==============

@main.route('/transfer-universal', methods=['POST'])
@login_required
def transfer_universal():
    """Universal transfer - works for all users using unique IDs"""
    from models import UserProfile
    
    recipient_id = request.form.get('recipient_id', '').strip()
    amount = int(request.form.get('amount', 0))
    purpose = request.form.get('purpose', 'Transfer')
    
    # Validate amount
    if amount <= 0:
        flash('Amount must be greater than 0.', 'danger')
        return redirect(request.referrer or url_for('main.index'))
    
    if current_user.coins < amount:
        flash(f'Insufficient balance. You have {current_user.coins} MET.', 'danger')
        return redirect(request.referrer or url_for('main.index'))
    
    # Find recipient by multiple methods
    recipient = None
    search_method = "username"
    
    # Method 1: Try username first
    recipient = User.query.filter_by(username=recipient_id).first()
    
    # Method 2: Search by Registration Number (students)
    if not recipient:
        profile = UserProfile.query.filter_by(register_number=recipient_id).first()
        if profile:
            recipient = profile.user
            search_method = "registration number"
    
    # Method 3: Search by Employee ID (lecturers)
    if not recipient:
        profile = UserProfile.query.filter_by(employee_id=recipient_id).first()
        if profile:
            recipient = profile.user
            search_method = "employee ID"
    
    # Method 4: Search by Shop Name (merchants)
    if not recipient:
        profile = UserProfile.query.filter(
            UserProfile.shop_name.ilike(f'%{recipient_id}%')
        ).first()
        if profile:
            recipient = profile.user
            search_method = "shop name"
    
    # Method 5: Case-insensitive username search
    if not recipient:
        recipient = User.query.filter(User.username.ilike(recipient_id)).first()
        if recipient:
            search_method = "username"
    
    if not recipient:
        flash(f'Recipient "{recipient_id}" not found. Please check the ID and try again.', 'danger')
        return redirect(request.referrer or url_for('main.index'))
    
    if recipient.id == current_user.id:
        flash('You cannot transfer to yourself!', 'warning')
        return redirect(request.referrer or url_for('main.index'))

    # Re-fetch recipient in the current session to avoid detached-object issues
    # (when found via UserProfile relationship, the object may be in a stale state)
    recipient = db.session.get(User, recipient.id)
    if not recipient:
        flash('Recipient account not found.', 'danger')
        return redirect(request.referrer or url_for('main.index'))

    # Perform transfer
    try:
        current_user.coins -= amount
        recipient.coins += amount

        db.session.add(current_user)
        db.session.add(recipient)
        # Create blockchain transaction
        tx_data = {
            "from": current_user.username,
            "to": recipient.username,
            "amount": amount,
            "type": "TRANSFER",
            "purpose": purpose,
            "timestamp": time.time()
        }
        get_blockchain().create_transaction(tx_data)
        block = get_blockchain().mine_pending_transactions(mining_reward_address="Transfer System")
        
        # Commit to database
        db.session.commit()
        
        flash(f'✅ Successfully sent {amount} MET to {recipient.username} (found by {search_method})!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Transfer failed: {str(e)}', 'danger')
        print(f"Transfer error: {e}")
    
    return redirect(request.referrer or url_for('main.index'))

# ============== REQUEST CENTER & APPROVAL SYSTEM ==============

@main.route('/request-center')
@login_required
def request_center():
    """Legacy redirect — request center removed; each section handles its own requests."""
    return redirect(url_for('main.lecturer_dashboard'))

@main.route('/request-coins', methods=['GET', 'POST'])
@login_required
def request_coins():
    """Lecturer requests coins for student rewards"""
    from models import CoinRequest
    
    if current_user.role not in ['lecturer', 'admin']:
        flash('Only lecturers can request coins.', 'danger')
        return redirect(url_for('main.student_dashboard'))
    
    if request.method == 'POST':
        amount = int(request.form.get('amount'))
        purpose = request.form.get('purpose')
        request_type = request.form.get('request_type', 'REWARD')
        
        new_request = CoinRequest(
            requester_id=current_user.id,
            amount=amount,
            purpose=purpose,
            request_type=request_type,
            coins_remaining=amount
        )
        
        db.session.add(new_request)
        
        # Log the request
        log = AuditLog(
            user_id=current_user.id,
            action='COIN_REQUEST',
            details=f'Requested {amount} coins for: {purpose}'
        )
        db.session.add(log)
        
        db.session.commit()
        
        flash(f'Coin request for {amount} MET submitted successfully! Awaiting approval.', 'success')
        return redirect(url_for('main.lecturer_dashboard'))
    
    return render_template('request_coins.html')

@main.route('/bank/approvals')
@login_required
def bank_approvals():
    """Bank dashboard for approving coin requests and competitions"""
    from models import CoinRequest, Competition, CourseAssignment
    
    if current_user.role != 'bank':
        flash('Only bank can access approval dashboard.', 'danger')
        return redirect(url_for('main.student_dashboard'))
    
    # Get pending requests
    pending_coin_requests = CoinRequest.query.filter_by(status='PENDING').order_by(CoinRequest.requested_at.desc()).all()
    pending_competitions = Competition.query.filter_by(approval_status='PENDING').order_by(Competition.created_at.desc()).all()
    pending_courses = CourseAssignment.query.filter_by(approval_status='PENDING').order_by(CourseAssignment.created_at.desc()).all()
    
    # Get recent approved/rejected
    recent_coin_requests = CoinRequest.query.filter(CoinRequest.status.in_(['APPROVED', 'REJECTED'])).order_by(CoinRequest.approved_at.desc()).limit(10).all()
    recent_competitions = Competition.query.filter(Competition.approval_status.in_(['APPROVED', 'REJECTED'])).order_by(Competition.approved_at.desc()).limit(10).all()
    recent_courses = CourseAssignment.query.filter(CourseAssignment.approval_status.in_(['APPROVED', 'REJECTED'])).order_by(CourseAssignment.approved_at.desc()).limit(10).all()

    approved_today_count = (
        len([r for r in recent_coin_requests if r.status == 'APPROVED']) +
        len([r for r in recent_competitions if r.approval_status == 'APPROVED']) +
        len([r for r in recent_courses if r.approval_status == 'APPROVED'])
    )
    rejected_today_count = (
        len([r for r in recent_coin_requests if r.status == 'REJECTED']) +
        len([r for r in recent_competitions if r.approval_status == 'REJECTED']) +
        len([r for r in recent_courses if r.approval_status == 'REJECTED'])
    )
    
    return render_template('bank_approvals.html', 
                         pending_coin_requests=pending_coin_requests,
                         pending_competitions=pending_competitions,
                         pending_courses=pending_courses,
                         recent_coin_requests=recent_coin_requests,
                         recent_competitions=recent_competitions,
                         recent_courses=recent_courses,
                         approved_today_count=approved_today_count,
                         rejected_today_count=rejected_today_count)

@main.route('/bank/approve-course/<int:course_id>', methods=['POST'])
@login_required
def approve_course(course_id):
    """Approve or reject lecturer-created assignments."""
    from models import CourseAssignment

    if current_user.role != 'bank':
        flash('Only bank can approve assignments.', 'danger')
        return redirect(url_for('main.student_dashboard'))

    course = CourseAssignment.query.get_or_404(course_id)
    action = request.form.get('action')
    notes = request.form.get('notes', '')

    if action == 'approve':
        course.approval_status = 'APPROVED'
        course.status = 'LIVE'
        course.approved_by = current_user.id
        course.approved_at = dt.utcnow()
        course.approval_notes = notes
        flash(f'Assignment "{course.title}" approved and published.', 'success')
    elif action == 'reject':
        course.approval_status = 'REJECTED'
        course.status = 'REJECTED'
        course.approved_by = current_user.id
        course.approved_at = dt.utcnow()
        course.approval_notes = notes
        flash(f'Assignment "{course.title}" rejected.', 'info')

    db.session.commit()
    return redirect(url_for('main.bank_dashboard', tab='approvals'))

@main.route('/bank/approve-coin-request/<int:request_id>', methods=['POST'])
@login_required
def approve_coin_request(request_id):
    """Approve or reject coin request"""
    from models import CoinRequest
    
    if current_user.role != 'bank':
        flash('Only bank can approve requests.', 'danger')
        return redirect(url_for('main.student_dashboard'))
    
    coin_request = CoinRequest.query.get_or_404(request_id)
    action = request.form.get('action')  # 'approve' or 'reject'
    notes = request.form.get('notes', '')
    
    if action == 'approve':
        coin_request.status = 'APPROVED'
        coin_request.approved_by = current_user.id
        coin_request.approved_at = dt.utcnow()
        coin_request.approval_notes = notes
        coin_request.coins_remaining = coin_request.amount
        
        # Transfer coins to lecturer (they get a reward pool balance)
        lecturer = User.query.get(coin_request.requester_id)
        # Note: Coins are tracked via coin_request.coins_remaining, not added to lecturer's personal balance
        
        flash(f'Coin request for {coin_request.amount} MET approved!', 'success')
        
        # Log approval
        log = AuditLog(
            user_id=current_user.id,
            action='COIN_REQUEST_APPROVED',
            details=f'Approved {coin_request.amount} coins for {lecturer.username}'
        )
        db.session.add(log)
        
    elif action == 'reject':
        coin_request.status = 'REJECTED'
        coin_request.approved_by = current_user.id
        coin_request.approved_at = dt.utcnow()
        coin_request.approval_notes = notes
        
        flash(f'Coin request rejected.', 'info')
        
        log = AuditLog(
            user_id=current_user.id,
            action='COIN_REQUEST_REJECTED',
            details=f'Rejected coin request from {User.query.get(coin_request.requester_id).username}'
        )
        db.session.add(log)
    
    db.session.commit()
    
    return redirect(url_for('main.bank_dashboard', tab='approvals'))

@main.route('/bank/approve-competition/<int:competition_id>', methods=['POST'])
@login_required
def approve_competition(competition_id):
    """Approve or reject competition"""
    from models import Competition
    
    if current_user.role != 'bank':
        flash('Only bank can approve competitions.', 'danger')
        return redirect(url_for('main.student_dashboard'))
    
    competition = Competition.query.get_or_404(competition_id)
    action = request.form.get('action')  # 'approve' or 'reject'
    notes = request.form.get('notes', '')
    
    if action == 'approve':
        competition.approval_status = 'APPROVED'
        competition.status = 'ACTIVE'
        competition.approved_by = current_user.id
        competition.approved_at = dt.utcnow()
        competition.approval_notes = notes
        
        flash(f'Competition "{competition.name}" approved and activated!', 'success')
        
        log = AuditLog(
            user_id=current_user.id,
            action='COMPETITION_APPROVED',
            details=f'Approved competition: {competition.name}'
        )
        db.session.add(log)
        
    elif action == 'reject':
        competition.approval_status = 'REJECTED'
        competition.status = 'CANCELLED'
        competition.approved_by = current_user.id
        competition.approved_at = dt.utcnow()
        competition.approval_notes = notes
        
        flash(f'Competition rejected.', 'info')
        
        log = AuditLog(
            user_id=current_user.id,
            action='COMPETITION_REJECTED',
            details=f'Rejected competition: {competition.name}'
        )
        db.session.add(log)
    
    db.session.commit()
    
    return redirect(url_for('main.bank_dashboard', tab='approvals'))

# ============== END REQUEST CENTER ==============

@main.route('/competition/')
@main.route('/competition')
@login_required
def competitions():
    """Competitions hub for all roles with current and completed listings."""

    from models import Competition
    from datetime import datetime as dt_now
    today = dt_now.utcnow()

    all_competitions = []
    try:
        all_competitions = Competition.query.filter_by(approval_status='APPROVED').order_by(Competition.start_date.desc()).all()
    except Exception:
        pass

    active_competitions = [c for c in all_competitions
        if c.start_date <= today and (c.end_date is None or c.end_date >= today)]
    completed_competitions = [c for c in all_competitions
        if c.end_date is not None and c.end_date < today]

    selected_view = (request.args.get('view') or 'active').lower()
    if selected_view not in ['create', 'active', 'past']:
        selected_view = 'active'

    if current_user.role not in ['bank', 'lecturer', 'admin'] and selected_view == 'create':
        selected_view = 'active'

    return render_template('competitions.html',
        active_competitions=active_competitions,
        completed_competitions=completed_competitions,
        selected_view=selected_view)


@main.route('/competition/create', methods=['GET', 'POST'])
@login_required
def create_competition():
    """Create new competition (Bank/Lecturer only)"""
    from models import Competition
    
    if current_user.role not in ['bank', 'lecturer', 'admin']:
        flash('Only administrators and lecturers can create competitions.', 'danger')
        return redirect(url_for('main.competitions'))
    
    if request.method == 'POST':
        try:
            def safe_int(val, default=0):
                try:
                    return int(str(val).strip()) if val and str(val).strip() else default
                except (ValueError, TypeError):
                    return default

            name = (request.form.get('name') or '').strip()
            description = (request.form.get('description') or '').strip()
            competition_type = request.form.get('competition_type', 'other')
            start_date_str = request.form.get('start_date', '').strip()
            end_date_str = request.form.get('end_date', '').strip()
            max_winners = safe_int(request.form.get('max_winners'), 3)

            # Coin rewards — all optional
            coin_pool = safe_int(request.form.get('coin_pool'))
            coin_reward_first = safe_int(request.form.get('coin_reward_first'))
            coin_reward_second = safe_int(request.form.get('coin_reward_second'))
            coin_reward_third = safe_int(request.form.get('coin_reward_third'))
            coin_reward_participation = safe_int(request.form.get('coin_reward_participation'))

            if not name:
                flash('Competition name is required.', 'danger')
                return redirect(url_for('main.create_competition'))

            if not start_date_str:
                flash('Start date is required.', 'danger')
                return redirect(url_for('main.create_competition'))

            try:
                start_date = dt.strptime(start_date_str, '%Y-%m-%d')
            except ValueError:
                flash(f'Invalid start date format: {start_date_str}. Use YYYY-MM-DD.', 'danger')
                return redirect(url_for('main.create_competition'))

            end_date = None
            if end_date_str:
                try:
                    end_date = dt.strptime(end_date_str, '%Y-%m-%d')
                except ValueError:
                    flash(f'Invalid end date format: {end_date_str}. Use YYYY-MM-DD.', 'danger')
                    return redirect(url_for('main.create_competition'))

            # Ensure competition table has all required columns (auto-migration)
            ensure_schema_compatibility()

            new_competition = Competition(
                name=name,
                description=description,
                competition_type=competition_type,
                start_date=start_date,
                end_date=end_date,
                max_winners=max_winners,
                created_by=current_user.id,
                status='PENDING',
                coin_pool=coin_pool,
                coin_reward_first=coin_reward_first,
                coin_reward_second=coin_reward_second,
                coin_reward_third=coin_reward_third,
                coin_reward_participation=coin_reward_participation
            )

            # Set approval_status if column exists
            try:
                new_competition.approval_status = 'PENDING'
            except Exception:
                pass

            db.session.add(new_competition)
            db.session.commit()

            flash(f'Competition "{name}" created successfully! Awaiting approval from bank.', 'success')
            return redirect(url_for('main.competitions'))

        except Exception as e:
            db.session.rollback()
            import traceback
            print(f"Competition creation error: {e}\n{traceback.format_exc()}")
            flash(f'Error creating competition: {str(e)}', 'danger')
            return redirect(url_for('main.create_competition'))

    # Load all competitions for the listing
    from datetime import datetime as dt_now
    today = dt_now.utcnow()
    all_competitions = []
    try:
        all_competitions = Competition.query.filter_by(approval_status='APPROVED').order_by(Competition.start_date.desc()).all()
    except Exception:
        pass

    active_competitions = [c for c in all_competitions
        if c.start_date <= today and (c.end_date is None or c.end_date >= today)]
    past_competitions = [c for c in all_competitions
        if c.end_date is not None and c.end_date < today]

    # Also include current user's pending/rejected competitions
    my_pending = []
    try:
        my_pending = Competition.query.filter_by(
            created_by=current_user.id
        ).filter(Competition.approval_status.in_(['PENDING', 'REJECTED'])).order_by(Competition.created_at.desc()).all()
    except Exception:
        pass

    return render_template('create_competition.html',
        active_competitions=active_competitions,
        past_competitions=past_competitions,
        my_pending=my_pending,
        today=today)

@main.route('/competition/<int:competition_id>/edit', methods=['POST'])
@login_required
def edit_competition(competition_id):
    """Edit an existing competition (owner or admin only)"""
    from models import Competition

    if current_user.role not in ['bank', 'lecturer', 'admin']:
        flash('Only administrators and lecturers can edit competitions.', 'danger')
        return redirect(url_for('main.create_competition'))

    competition = Competition.query.get_or_404(competition_id)

    if competition.created_by != current_user.id and current_user.role != 'admin':
        flash('You can only edit your own competitions.', 'danger')
        return redirect(url_for('main.create_competition'))

    try:
        def safe_int(val, default=0):
            try:
                return int(str(val).strip()) if val and str(val).strip() else default
            except (ValueError, TypeError):
                return default

        name = (request.form.get('name') or '').strip()
        description = (request.form.get('description') or '').strip()
        competition_type = request.form.get('competition_type', competition.competition_type or 'other')
        start_date_str = (request.form.get('start_date') or '').strip()
        end_date_str = (request.form.get('end_date') or '').strip()
        max_winners = safe_int(request.form.get('max_winners'), 3)
        coin_pool = safe_int(request.form.get('coin_pool'))
        coin_reward_first = safe_int(request.form.get('coin_reward_first'))
        coin_reward_second = safe_int(request.form.get('coin_reward_second'))
        coin_reward_third = safe_int(request.form.get('coin_reward_third'))
        coin_reward_participation = safe_int(request.form.get('coin_reward_participation'))

        if not name:
            flash('Competition name is required.', 'danger')
            return redirect(url_for('main.create_competition'))

        if start_date_str:
            try:
                competition.start_date = dt.strptime(start_date_str, '%Y-%m-%d')
            except ValueError:
                flash(f'Invalid start date: {start_date_str}', 'danger')
                return redirect(url_for('main.create_competition'))

        competition.end_date = None
        if end_date_str:
            try:
                competition.end_date = dt.strptime(end_date_str, '%Y-%m-%d')
            except ValueError:
                flash(f'Invalid end date: {end_date_str}', 'danger')
                return redirect(url_for('main.create_competition'))

        competition.name = name
        competition.description = description
        competition.competition_type = competition_type
        competition.max_winners = max_winners
        competition.coin_pool = coin_pool
        competition.coin_reward_first = coin_reward_first
        competition.coin_reward_second = coin_reward_second
        competition.coin_reward_third = coin_reward_third
        competition.coin_reward_participation = coin_reward_participation

        db.session.add(competition)
        db.session.commit()

        flash(f'Competition "{competition.name}" updated successfully!', 'success')

    except Exception as e:
        db.session.rollback()
        import traceback
        print(f"Competition edit error: {e}\n{traceback.format_exc()}")
        flash(f'Error updating competition: {str(e)}', 'danger')

    return redirect(url_for('main.create_competition'))


@main.route('/competition/<int:competition_id>/award', methods=['GET', 'POST'])
@login_required
def award_nft(competition_id):
    """Award NFT certificate to competition winner"""
    from models import Competition, NFT
    
    if current_user.role not in ['bank', 'lecturer', 'admin']:
        flash('Only administrators and lecturers can award NFTs.', 'danger')
        return redirect(url_for('main.lecturer_dashboard'))
    
    competition = Competition.query.get_or_404(competition_id)
    
    if request.method == 'POST':
        student_username = request.form.get('student_username')
        achievement_type = request.form.get('achievement_type')  # first_place, second_place, third_place
        custom_title = request.form.get('custom_title', '')
        
        student = User.query.filter_by(username=student_username, role='student').first()
        
        if not student:
            flash('Student not found.', 'danger')
            return redirect(url_for('main.award_nft', competition_id=competition_id))
        
        # Check if student already has NFT for this competition
        existing_nft = NFT.query.filter_by(owner_id=student.id, competition_id=competition.id).first()
        if existing_nft:
            flash(f'{student.username} already has an NFT for this competition.', 'warning')
            return redirect(url_for('main.award_nft', competition_id=competition_id))
        
        # Generate NFT
        token_id = generate_nft_token_id()
        
        # Create title based on achievement
        achievement_titles = {
            'first_place': 'First Place',
            'second_place': 'Second Place', 
            'third_place': 'Third Place',
            'participation': 'Participation',
            'winner': 'Winner'
        }
        
        nft_title = custom_title if custom_title else f"{achievement_titles.get(achievement_type, 'Achievement')} - {competition.name}"
        
        # Determine rarity
        rarity_map = {
            'first_place': 'LEGENDARY',
            'second_place': 'RARE',
            'third_place': 'RARE',
            'winner': 'RARE',
            'participation': 'COMMON'
        }
        rarity = rarity_map.get(achievement_type, 'COMMON')
        
        # Create NFT
        new_nft = NFT(
            token_id=token_id,
            owner_id=student.id,
            competition_id=competition.id,
            title=nft_title,
            description=f"Certificate for {achievement_titles.get(achievement_type, 'achievement')} in {competition.name}",
            achievement_type=achievement_type,
            rarity=rarity,
            minted_by=current_user.id,
            nft_metadata=json_lib.dumps({
                'competition_name': competition.name,
                'competition_type': competition.competition_type,
                'awarded_by': current_user.username,
                'award_date': dt.utcnow().isoformat()
            })
        )
        
        # Mint to blockchain
        nft_data = {
            'token_id': token_id,
            'owner': student.username,
            'title': nft_title,
            'minted_by': current_user.username
        }
        blockchain_hash = mint_nft_to_blockchain(nft_data)
        new_nft.blockchain_hash = blockchain_hash
        
        db.session.add(new_nft)
        
        # Award coins based on achievement type
        coin_reward = 0
        if achievement_type == 'first_place':
            coin_reward = competition.coin_reward_first or 0
        elif achievement_type == 'second_place':
            coin_reward = competition.coin_reward_second or 0
        elif achievement_type == 'third_place':
            coin_reward = competition.coin_reward_third or 0
        else:
            coin_reward = competition.coin_reward_participation or 0

        # Transfer coins to student — draw from bank (bank approved this competition)
        if coin_reward > 0:
            bank = User.query.filter_by(role='bank').first()
            if bank and bank.coins >= coin_reward:
                bank.coins -= coin_reward
                student.coins += coin_reward
                # Sync coin_pool bookkeeping if set
                if competition.coin_pool and competition.coin_pool >= coin_reward:
                    competition.coin_pool -= coin_reward

                # Record on blockchain
                tx_data = {
                    "from": "Blockchain Centre",
                    "to": student.username,
                    "amount": coin_reward,
                    "type": "COMPETITION_REWARD",
                    "reason": f"Competition reward: {nft_title}",
                    "timestamp": time.time()
                }
                get_blockchain().create_transaction(tx_data)
                get_blockchain().mine_pending_transactions(mining_reward_address="Blockchain Centre")
                flash(f'NFT Certificate and {coin_reward} MET awarded to {student.username}!', 'success')
            else:
                flash(f'NFT awarded to {student.username}! (Coin reward of {coin_reward} MET skipped — bank insufficient funds)', 'warning')
        else:
            flash(f'NFT Certificate awarded to {student.username} successfully!', 'success')
        
        # Create audit log
        log = AuditLog(
            user_id=current_user.id,
            action='NFT_AWARDED',
            details=f'Awarded NFT "{nft_title}" and {coin_reward} coins to {student.username} for {competition.name}'
        )
        db.session.add(log)
        
        db.session.commit()
        
        # Send WhatsApp notification (non-blocking)
        try:
            if student.profile and student.profile.mobile_number:
                # You can create a WhatsApp template for NFT awards
                print(f"📲 Sending NFT award notification to {student.username}")
        except Exception as e:
            print(f"WhatsApp notification failed: {e}")
        
        return redirect(url_for('main.award_nft', competition_id=competition_id))
    
    # GET request - show award form
    students = User.query.filter_by(role='student', is_approved=True).all()
    awarded_nfts = NFT.query.filter_by(competition_id=competition.id).all()
    
    return render_template('award_nft.html', 
                         competition=competition,
                         students=students,
                         awarded_nfts=awarded_nfts)

# Duplicate route removed - using view_nfts above

@main.route('/nft/<token_id>')
@login_required
def view_nft(token_id):
    """View NFT details"""
    from models import NFT
    
    nft = NFT.query.filter_by(token_id=token_id).first_or_404()
    
    # Parse metadata
    metadata = {}
    if nft.metadata:
        try:
            metadata = json_lib.loads(nft.metadata)
        except:
            pass
    
    return render_template('nft_detail.html', nft=nft, metadata=metadata)

# Error handlers
@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors gracefully"""
    return render_template('index.html'), 500

@app.errorhandler(Exception)
def handle_exception(error):
    """Catch-all error handler to prevent crashes"""
    print(f"⚠️ Unhandled exception: {error}")
    import traceback
    print(traceback.format_exc())
    # Return simple error page
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>CampusCoin - Maintenance</title>
        <style>
            body { font-family: Arial; max-width: 600px; margin: 100px auto; text-align: center; }
            h1 { color: #d4a017; }
        </style>
    </head>
    <body>
        <h1>CampusCoin</h1>
        <h2>System Initializing...</h2>
        <p>The blockchain is being set up. Please refresh in a moment.</p>
        <p><a href="/">&larr; Back to Home</a></p>
        <hr>
        <small>CampusCoin | MIT FGC Mysore</small>
    </body>
    </html>
    """, 500

app.register_blueprint(main)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False, host='0.0.0.0', port=5050)
