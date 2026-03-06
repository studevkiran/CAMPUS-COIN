from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, AuditLog, UserProfile
from sqlalchemy import func
# Supabase integration kept for future use - currently disabled
# from supabase_auth_service import SupabaseAuthService

from functools import wraps

auth = Blueprint('auth', __name__)
# supabase_auth = SupabaseAuthService()  # Disabled for now - use old system

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                flash('Access denied. You do not have sufficient privileges.', 'danger')
                return redirect(url_for('main.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please provide both username and password.', 'danger')
            return redirect(url_for('auth.login'))
        
        # Simple username/password authentication (old system)
        user = User.query.filter(func.lower(User.username) == username.lower()).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            
            # Log the login action
            try:
                log = AuditLog(user_id=user.id, action='LOGIN', details='User logged in successfully')
                db.session.add(log)
                db.session.commit()
            except Exception as log_error:
                print(f"Audit log error: {log_error}")
                # Continue even if audit log fails
            
            # Check for approval (skip for Bank/Admin and Tourists/Villagers/Youth)
            if user.role not in ['bank', 'student'] and not user.is_approved:
                logout_user()
                flash('Account pending Blockchain Centre approval. Please wait for verification.', 'warning')
                return redirect(url_for('auth.login'))
            
            # Role-based redirect
            if user.role == 'bank':
                return redirect(url_for('main.bank_dashboard'))
            elif user.role == 'lecturer':
                return redirect(url_for('main.lecturer_dashboard'))
            elif user.role == 'merchant':
                return redirect(url_for('main.merchant_dashboard'))
            return redirect(url_for('main.student_dashboard'))
        else:
            flash('Login failed. Check your credentials.', 'danger')
            return redirect(url_for('auth.login'))
    
    # GET request - render login page (old UI with role selector)
    return render_template('login.html', supabase_enabled=False)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password')
        role = request.form.get('role')
        full_name = (request.form.get('full_name') or '').strip()

        register_number = request.form.get('register_number')
        course = request.form.get('course')

        department = request.form.get('department')
        employee_id = request.form.get('employee_id')

        shop_name = request.form.get('shop_name')
        owner_name = request.form.get('owner_name')

        mobile_number = (request.form.get('mobile_number') or '').strip()
        email = (request.form.get('email') or '').strip().lower()

        if role not in ['student', 'lecturer', 'merchant', 'bank']:
            flash('Invalid role selected.', 'danger')
            return redirect(url_for('auth.register'))

        if not all([username, password, full_name, mobile_number, email]):
            flash('Please fill all required fields.', 'warning')
            return redirect(url_for('auth.register'))

        if role == 'student' and (not register_number or not course):
            flash('Registration number and category are required for participants.', 'warning')
            return redirect(url_for('auth.register'))

        if role == 'lecturer' and (not department or not employee_id):
            flash('Department and officer ID are required for forest officers.', 'warning')
            return redirect(url_for('auth.register'))

        if role == 'merchant' and (not shop_name or not owner_name):
            flash('Store name and owner name are required for village stores.', 'warning')
            return redirect(url_for('auth.register'))

        if UserProfile.query.filter_by(email=email).first():
            flash('Email already registered.', 'warning')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'warning')
            return redirect(url_for('auth.register'))

        # Simple password hashing (old system - Supabase disabled)
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

        # Auto-approve tourists/villagers/youth (student role), others need verification
        is_auto_approved = (role == 'student')
        
        new_user = User(username=username, password=hashed_password, role=role, is_approved=is_auto_approved)
        db.session.add(new_user)
        db.session.flush()

        new_profile = UserProfile(
            user_id=new_user.id,
            full_name=full_name,
            register_number=register_number if role == 'student' else None,
            course=course if role == 'student' else None,
            department=department if role == 'lecturer' else None,
            employee_id=employee_id if role == 'lecturer' else None,
            shop_name=shop_name if role == 'merchant' else None,
            owner_name=owner_name if role == 'merchant' else None,
            mobile_number=mobile_number,
            email=email
        )
        db.session.add(new_profile)
        db.session.commit()
        
        # Auto-approve tourists/villagers/youth (student role)
        if role == 'student':
            flash('Account created! You can now login and start earning tokens.', 'success')
        else:
            flash('Account created! Pending Blockchain Centre approval. Forest Officers and Village Stores require verification.', 'info')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
