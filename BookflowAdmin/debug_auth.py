from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from models import User
from app import db

debug_bp = Blueprint('debug', __name__)

@debug_bp.route('/debug/session')
def debug_session():
    return jsonify({
        'session_data': dict(session),
        'user_authenticated': current_user.is_authenticated,
        'user_id': current_user.get_id() if current_user.is_authenticated else None,
        'user_username': current_user.username if current_user.is_authenticated else None,
        'session_permanent': session.permanent
    })

@debug_bp.route('/debug/login-test', methods=['POST'])
def login_test():
    username = request.form.get('username', 'admin')
    password = request.form.get('password', 'admin123')
    
    user = User.query.filter_by(username=username).first()
    
    if user and check_password_hash(user.password_hash, password):
        login_user(user, remember=True)
        session.permanent = True
        
        return jsonify({
            'success': True,
            'user_authenticated': current_user.is_authenticated,
            'user_id': current_user.get_id(),
            'session_data': dict(session),
            'redirect_url': url_for('reports.dashboard')
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Invalid credentials',
            'user_found': user is not None
        })