from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, AuditLog

from functools import wraps

auth = Blueprint('auth', __name__)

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
            username = request.form.get('username')
            password = request.form.get('password')
            
            if not username or not password:
                flash('Please provide both username and password.', 'danger')
                return render_template('login.html')
            
            user = User.query.filter_by(username=username).first()
            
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

                # Check for approval (skip for Bank/Admin to avoid lockout if they are the first user)
                if user.role != 'bank' and not user.is_approved:
                    logout_user()
                    flash('Account pending Bank approval. Please wait for verification.', 'warning')
                    return redirect(url_for('auth.login'))
                
                if user.role == 'bank':
                    return redirect(url_for('main.bank_dashboard'))
                elif user.role == 'lecturer':
                    return redirect(url_for('main.lecturer_dashboard'))
                elif user.role == 'principal':
                    return redirect(url_for('main.principal_dashboard'))
                elif user.role == 'merchant':
                    return redirect(url_for('main.merchant_dashboard'))
                return redirect(url_for('main.student_dashboard'))
            else:
                flash('Login failed. Check your credentials.', 'danger')
        except Exception as e:
            print(f"Login error: {str(e)}")
            import traceback
            traceback.print_exc()
            flash('An error occurred during login. Please try again.', 'danger')
            
    return render_template('login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role') # In real app, role selection should be restricted
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'warning')
            return redirect(url_for('auth.register'))
            
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

        new_user = User(username=username, password=hashed_password, role=role)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created! Pending Bank approval. Please wait.', 'info')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
