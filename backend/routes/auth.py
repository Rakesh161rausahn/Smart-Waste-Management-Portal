"""
Authentication Routes for Smart Waste Management Portal

This module handles student and admin authentication endpoints.
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, Student, Admin

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register_student():
    """
    Register new student with email and OTP verification.
    
    Expected JSON:
    {
        "email": "student@example.com",
        "name": "John Doe",
        "phone": "+1234567890"  // optional
    }
    
    TODO: Add input validation and sanitization
    TODO: Implement CAPTCHA for bot prevention
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email', '').strip().lower()
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip() if data.get('phone') else None
        
        # Basic validation
        if not email or not name:
            return jsonify({'error': 'Email and name are required'}), 400
        
        if '@' not in email:
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Use auth service to register student
        success, message, data_result = current_app.auth_service.register_student_with_email(
            email, name, phone
        )
        
        if success:
            return jsonify({
                'message': message,
                'data': data_result
            }), 201
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500


@auth_bp.route('/verify-otp', methods=['POST'])
def verify_registration_otp():
    """
    Verify OTP and complete student registration.
    
    Expected JSON:
    {
        "email": "student@example.com",
        "otp": "123456"
    }
    
    TODO: Add OTP attempt rate limiting
    TODO: Implement automatic OTP cleanup
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email', '').strip().lower()
        otp = data.get('otp', '').strip()
        
        # Basic validation
        if not email or not otp:
            return jsonify({'error': 'Email and OTP are required'}), 400
        
        # Use auth service to verify OTP
        success, message, data_result = current_app.auth_service.verify_otp_and_complete_registration(
            email, otp
        )
        
        if success:
            return jsonify({
                'message': message,
                'data': data_result
            }), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': f'OTP verification failed: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login_student():
    """
    Initiate student login with email OTP.
    
    Expected JSON:
    {
        "email": "student@example.com"
    }
    
    TODO: Add device fingerprinting for security
    TODO: Implement trusted device management
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email', '').strip().lower()
        
        # Basic validation
        if not email:
            return jsonify({'error': 'Email is required'}), 400
        
        # Use auth service to initiate login
        success, message, data_result = current_app.auth_service.login_student_with_email(email)
        
        if success:
            return jsonify({
                'message': message,
                'data': data_result
            }), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': f'Login initiation failed: {str(e)}'}), 500


@auth_bp.route('/verify-login', methods=['POST'])
def verify_login_otp():
    """
    Verify login OTP and get access token.
    
    Expected JSON:
    {
        "email": "student@example.com",
        "otp": "123456"
    }
    
    TODO: Add device tracking for security monitoring
    TODO: Implement login notification emails
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email', '').strip().lower()
        otp = data.get('otp', '').strip()
        
        # Basic validation
        if not email or not otp:
            return jsonify({'error': 'Email and OTP are required'}), 400
        
        # Use auth service to verify login OTP
        success, message, data_result = current_app.auth_service.verify_login_otp(email, otp)
        
        if success:
            return jsonify({
                'message': message,
                'data': data_result
            }), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': f'Login verification failed: {str(e)}'}), 500


@auth_bp.route('/admin/login', methods=['POST'])
def login_admin():
    """
    Admin login with email and password.
    
    Expected JSON:
    {
        "email": "admin@example.com",
        "password": "admin_password"
    }
    
    TODO: Add admin-specific security measures
    TODO: Implement admin session timeout
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Basic validation
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Use auth service to login admin
        success, message, data_result = current_app.auth_service.login_admin(email, password)
        
        if success:
            return jsonify({
                'message': message,
                'data': data_result
            }), 200
        else:
            return jsonify({'error': message}), 401
            
    except Exception as e:
        return jsonify({'error': f'Admin login failed: {str(e)}'}), 500


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """
    Get current user profile information.
    
    TODO: Add profile picture support
    TODO: Implement profile update endpoint
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_type = claims.get('type')
        
        if user_type == 'student':
            student = Student.query.get(int(current_user_id))
            if not student or not student.is_active:
                return jsonify({'error': 'Student not found'}), 404
            
            return jsonify({
                'user': student.to_dict(),
                'type': 'student'
            }), 200
            
        elif user_type == 'admin':
            admin = Admin.query.get(int(current_user_id))
            if not admin or not admin.is_active:
                return jsonify({'error': 'Admin not found'}), 404
            
            return jsonify({
                'user': admin.to_dict(),
                'type': 'admin'
            }), 200
        
        else:
            return jsonify({'error': 'Invalid user type'}), 400
            
    except Exception as e:
        return jsonify({'error': f'Failed to get profile: {str(e)}'}), 500


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    Logout current user (placeholder for token blacklisting).
    
    TODO: Implement JWT token blacklisting
    TODO: Add logout notification to other sessions
    """
    try:
        # TODO: Add token to blacklist when implemented
        return jsonify({'message': 'Logged out successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': f'Logout failed: {str(e)}'}), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required()
def refresh_token():
    """
    Refresh access token.
    
    TODO: Implement refresh token mechanism
    TODO: Add token rotation for security
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Generate new access token
        from flask_jwt_extended import create_access_token
        new_token = create_access_token(
            identity=current_user_id,
            additional_claims=claims
        )
        
        return jsonify({
            'access_token': new_token,
            'message': 'Token refreshed successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Token refresh failed: {str(e)}'}), 500
