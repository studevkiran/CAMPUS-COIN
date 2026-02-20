from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, AuditLog, UserProfile
from sqlalchemy import func
from supabase_auth_service import SupabaseAuthService

from functools import wraps

auth = Blueprint('auth', __name__)
supabase_auth = SupabaseAuthService()


def _resolve_email_for_login(identifier):
    if '@' in identifier:
        return identifier.lower()

    local_user = User.query.filter(func.lower(User.username) == identifier.lower()).first()
    if local_user and local_user.profile and local_user.profile.email:
        return local_user.profile.email.lower()
    return None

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
        try:
            username = (request.form.get('username') or '').strip()
            password = request.form.get('password')
            
            if not username or not password:
                flash('Please provide both username and password.', 'danger')
                return render_template('login.html', supabase_enabled=supabase_auth.enabled)
            
            user = None
            is_valid_login = False

            if supabase_auth.enabled:
                email = _resolve_email_for_login(username)
                if not email:
                    flash('No account found for the provided username/email.', 'danger')
                    return render_template('login.html', supabase_enabled=supabase_auth.enabled)

                sign_in_result = supabase_auth.sign_in_email(email, password)
                if not sign_in_result['success']:
                    flash('Login failed. Check your credentials.', 'danger')
                    return render_template('login.html', supabase_enabled=supabase_auth.enabled)

                user = User.query.join(UserProfile).filter(func.lower(UserProfile.email) == email.lower()).first()
                if user and sign_in_result.get('user_id') and user.supabase_uid != sign_in_result['user_id']:
                    user.supabase_uid = sign_in_result['user_id']
                    db.session.commit()

                is_valid_login = user is not None
            else:
                user = User.query.filter(func.lower(User.username) == username.lower()).first()
                is_valid_login = bool(user and check_password_hash(user.password, password))

            if is_valid_login:
                login_user(user)
                # Log the login action
                try:
                    log = AuditLog(user_id=user.id, action='LOGIN', details='User logged in successfully')
                    db.session.add(log)
                    db.session.commit()
                except Exception as log_error:
                    print(f"Audit log error: {log_error}")
                    # Continue even if audit log fails

                # Check for approval (skip for Bank/Admin to avoid lockout if they are the first user)
                if user.role != 'bank' and not user.is_approved:
                    logout_user()
                    flash('Account pending Blockchain Centre approval. Please wait for verification.', 'warning')
                    return redirect(url_for('auth.login'))
                
                if user.role == 'bank':
                    return redirect(url_for('main.bank_dashboard'))
                elif user.role == 'lecturer':
                    return redirect(url_for('main.lecturer_dashboard'))
                elif user.role == 'merchant':
                    return redirect(url_for('main.merchant_dashboard'))
                return redirect(url_for('main.student_dashboard'))
            else:
                flash('Login failed. Check your credentials.', 'danger')
                return render_template('login.html', supabase_enabled=supabase_auth.enabled)
        except Exception as e:
            print(f"Login error: {str(e)}")
            import traceback
            traceback.print_exc()
            flash('An error occurred during login. Please try again.', 'danger')
            return render_template('login.html', supabase_enabled=supabase_auth.enabled)
    
    # GET request - render login page
    return render_template('login.html', supabase_enabled=supabase_auth.enabled)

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
            flash('Register number and course are required for students.', 'warning')
            return redirect(url_for('auth.register'))

        if role == 'lecturer' and (not department or not employee_id):
            flash('Department and employee ID are required for faculty.', 'warning')
            return redirect(url_for('auth.register'))

        if role == 'merchant' and (not shop_name or not owner_name):
            flash('Shop name and owner name are required for merchants.', 'warning')
            return redirect(url_for('auth.register'))

        if UserProfile.query.filter_by(email=email).first():
            flash('Email already registered.', 'warning')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'warning')
            return redirect(url_for('auth.register'))

        supabase_uid = None
        if supabase_auth.enabled:
            sign_up_result = supabase_auth.sign_up_email(
                email=email,
                password=password,
                metadata={
                    'username': username,
                    'role': role,
                    'full_name': full_name,
                },
            )
            if not sign_up_result['success']:
                flash(f"Registration failed: {sign_up_result['error']}", 'danger')
                return redirect(url_for('auth.register'))
            supabase_uid = sign_up_result.get('user_id')
            
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

        new_user = User(username=username, supabase_uid=supabase_uid, password=hashed_password, role=role)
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
        
        flash('Account created! Pending Blockchain Centre approval. Please wait.', 'info')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
