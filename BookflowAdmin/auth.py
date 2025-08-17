from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from models import User
from app import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # If user is already authenticated, redirect to dashboard
    if current_user.is_authenticated:
        print(f"User already authenticated: {current_user.username}")
        return redirect(url_for('reports.dashboard'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            print(f"Password verified for user: {user.username}")
            login_success = login_user(user, remember=True)
            print(f"Login user result: {login_success}")
            print(f"Current user after login: {current_user.is_authenticated}")
            
            from flask import session
            print(f"Session data: {dict(session)}")
            
            next_page = request.args.get('next')
            if next_page and next_page != '/auth/login':
                response = redirect(next_page)
                print(f"Redirecting to next page: {next_page}")
            else:
                response = redirect(url_for('reports.dashboard'))
                print(f"Redirecting to dashboard: {url_for('reports.dashboard')}")
            
            # Add a header to help with browser redirect issues
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            return response
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@auth_bp.route('/logout')

def logout():
    logout_user()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/change-password', methods=['GET', 'POST'])

def change_password():
    if request.method == 'POST':
        current_password = request.form['current_password']
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        if not check_password_hash(current_user.password_hash, current_password):
            flash('Current password is incorrect', 'error')
        elif new_password != confirm_password:
            flash('New passwords do not match', 'error')
        else:
            current_user.password_hash = generate_password_hash(new_password)
            db.session.commit()
            flash('Password changed successfully', 'success')
            return redirect(url_for('reports.dashboard'))
    
    return render_template('auth/change_password.html')
