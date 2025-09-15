"""
Authentication Service for Smart Waste Management Portal

This service handles user authentication, OTP verification, and JWT tokens.
"""

import os
import uuid
from datetime import datetime, timedelta
from flask import current_app
from flask_jwt_extended import create_access_token, decode_token
from typing import Optional, Tuple, Dict

from models import db, Student, Admin, OTPVerification


class AuthService:
    """
    Service for handling authentication and authorization.
    
    TODO: Add rate limiting for login attempts
    TODO: Implement password strength validation
    TODO: Add session management and logout blacklisting
    """
    
    def __init__(self, email_service=None):
        """
        Initialize authentication service.
        
        Args:
            email_service: EmailService instance for sending OTPs
        """
        self.email_service = email_service
    
    def register_student_with_email(self, email: str, name: str, phone: str = None) -> Tuple[bool, str, Dict]:
        """
        Register new student with email and send OTP.
        
        Args:
            email (str): Student email address
            name (str): Student full name
            phone (str, optional): Student phone number
            
        Returns:
            Tuple[bool, str, Dict]: (success, message, data)
            
        TODO: Add email format validation
        TODO: Implement duplicate registration prevention
        """
        try:
            # Check if student already exists
            existing_student = Student.query.filter_by(email=email).first()
            if existing_student:
                return False, "Student with this email already exists", {}
            
            # Check if email verification is enabled
            email_verification_enabled = os.getenv('ENABLE_EMAIL_VERIFICATION', 'True').lower() == 'true'
            
            if email_verification_enabled:
                # Generate OTP
                otp_code = self.email_service.generate_otp() if self.email_service else "123456"
                
                # Save OTP for verification
                otp_record = OTPVerification(
                    email=email,
                    otp_code=otp_code,
                    purpose="registration",
                    expires_at=datetime.utcnow() + timedelta(minutes=10)
                )
                db.session.add(otp_record)
                
                # Create unverified student record
                student = Student(
                    email=email,
                    name=name,
                    phone=phone,
                    is_verified=False
                )
                db.session.add(student)
                db.session.commit()
                
                # Send OTP email
                if self.email_service:
                    self.email_service.send_otp_email(email, otp_code, "registration")
                
                return True, "Registration initiated. Please check your email for OTP.", {
                    "student_id": student.id,
                    "otp_sent": True
                }
            else:
                # Direct registration without email verification
                student = Student(
                    email=email,
                    name=name,
                    phone=phone,
                    is_verified=True  # Auto-verify when email verification is disabled
                )
                db.session.add(student)
                db.session.commit()
                
                # Generate access token
                access_token = create_access_token(
                    identity=str(student.id),
                    additional_claims={"type": "student", "email": email}
                )
                
                return True, "Registration completed successfully!", {
                    "student_id": student.id,
                    "access_token": access_token,
                    "student": {
                        "id": student.id,
                        "name": student.name,
                        "email": student.email,
                        "total_scans": student.total_scans,
                        "total_points": student.total_points
                    }
                }
            
        except Exception as e:
            db.session.rollback()
            return False, f"Registration failed: {str(e)}", {}
    
    def verify_otp_and_complete_registration(self, email: str, otp_code: str) -> Tuple[bool, str, Dict]:
        """
        Verify OTP and complete student registration.
        
        Args:
            email (str): Student email address
            otp_code (str): OTP code provided by user
            
        Returns:
            Tuple[bool, str, Dict]: (success, message, data)
            
        TODO: Add OTP attempt limiting
        TODO: Implement automatic cleanup of expired OTPs
        """
        try:
            # Find valid OTP record
            otp_record = OTPVerification.query.filter_by(
                email=email,
                otp_code=otp_code,
                purpose="registration",
                is_used=False
            ).first()
            
            if not otp_record:
                return False, "Invalid or expired OTP", {}
            
            if otp_record.is_expired():
                return False, "OTP has expired", {}
            
            # Find student record
            student = Student.query.filter_by(email=email).first()
            if not student:
                return False, "Student record not found", {}
            
            # Mark student as verified
            student.is_verified = True
            otp_record.is_used = True
            db.session.commit()
            
            # Generate access token
            access_token = create_access_token(
                identity=str(student.id),
                additional_claims={"type": "student", "email": email}
            )
            
            # Send welcome email
            if self.email_service:
                self.email_service.send_welcome_email(email, student.name)
            
            return True, "Registration completed successfully", {
                "access_token": access_token,
                "student": student.to_dict()
            }
            
        except Exception as e:
            db.session.rollback()
            return False, f"OTP verification failed: {str(e)}", {}
    
    def login_student_with_email(self, email: str) -> Tuple[bool, str, Dict]:
        """
        Initiate student login with email OTP.
        
        Args:
            email (str): Student email address
            
        Returns:
            Tuple[bool, str, Dict]: (success, message, data)
            
        TODO: Add login attempt rate limiting
        TODO: Implement account lockout for suspicious activity
        """
        try:
            # Check if student exists and is verified
            student = Student.query.filter_by(email=email, is_verified=True, is_active=True).first()
            if not student:
                return False, "Student not found or not verified", {}
            
            # Check if email verification is enabled
            email_verification_enabled = os.getenv('ENABLE_EMAIL_VERIFICATION', 'True').lower() == 'true'
            
            if email_verification_enabled:
                # Generate OTP
                otp_code = self.email_service.generate_otp() if self.email_service else "123456"
                
                # Save OTP for verification
                otp_record = OTPVerification(
                    email=email,
                    otp_code=otp_code,
                    purpose="login",
                    expires_at=datetime.utcnow() + timedelta(minutes=10)
                )
                db.session.add(otp_record)
                db.session.commit()
                
                # Send OTP email
                if self.email_service:
                    self.email_service.send_otp_email(email, otp_code, "login")
                
                return True, "Login OTP sent. Please check your email.", {
                    "otp_sent": True
                }
            else:
                # Direct login without OTP
                access_token = create_access_token(
                    identity=str(student.id),
                    additional_claims={"type": "student", "email": email}
                )
                
                return True, "Login successful!", {
                    "access_token": access_token,
                    "student": {
                        "id": student.id,
                        "name": student.name,
                        "email": student.email,
                        "total_scans": student.total_scans,
                        "total_points": student.total_points
                    }
                }
            
        except Exception as e:
            db.session.rollback()
            return False, f"Login initiation failed: {str(e)}", {}
    
    def verify_login_otp(self, email: str, otp_code: str) -> Tuple[bool, str, Dict]:
        """
        Verify login OTP and generate access token.
        
        Args:
            email (str): Student email address
            otp_code (str): OTP code provided by user
            
        Returns:
            Tuple[bool, str, Dict]: (success, message, data)
        """
        try:
            # Find valid OTP record
            otp_record = OTPVerification.query.filter_by(
                email=email,
                otp_code=otp_code,
                purpose="login",
                is_used=False
            ).first()
            
            if not otp_record:
                return False, "Invalid or expired OTP", {}
            
            if otp_record.is_expired():
                return False, "OTP has expired", {}
            
            # Find student record
            student = Student.query.filter_by(email=email, is_verified=True, is_active=True).first()
            if not student:
                return False, "Student record not found", {}
            
            # Mark OTP as used and update last login
            otp_record.is_used = True
            student.last_login = datetime.utcnow()
            db.session.commit()
            
            # Generate access token
            access_token = create_access_token(
                identity=str(student.id),
                additional_claims={"type": "student", "email": email}
            )
            
            return True, "Login successful", {
                "access_token": access_token,
                "student": student.to_dict()
            }
            
        except Exception as e:
            db.session.rollback()
            return False, f"Login verification failed: {str(e)}", {}
    
    def login_admin(self, email: str, password: str) -> Tuple[bool, str, Dict]:
        """
        Admin login with email and password.
        
        Args:
            email (str): Admin email address
            password (str): Admin password
            
        Returns:
            Tuple[bool, str, Dict]: (success, message, data)
            
        TODO: Add admin-specific rate limiting
        TODO: Implement admin session management
        """
        try:
            # Find admin record
            admin = Admin.query.filter_by(email=email, is_active=True).first()
            if not admin or not admin.check_password(password):
                return False, "Invalid email or password", {}
            
            # Update last login
            admin.last_login = datetime.utcnow()
            db.session.commit()
            
            # Generate access token
            access_token = create_access_token(
                identity=str(admin.id),
                additional_claims={"type": "admin", "email": email, "role": admin.role}
            )
            
            return True, "Admin login successful", {
                "access_token": access_token,
                "admin": admin.to_dict()
            }
            
        except Exception as e:
            db.session.rollback()
            return False, f"Admin login failed: {str(e)}", {}
    
    def verify_token(self, token: str) -> Tuple[bool, Dict]:
        """
        Verify JWT token and extract user information.
        
        Args:
            token (str): JWT access token
            
        Returns:
            Tuple[bool, Dict]: (is_valid, user_data)
            
        TODO: Add token blacklisting for logout
        TODO: Implement token refresh mechanism
        """
        try:
            decoded_token = decode_token(token)
            user_id = decoded_token['sub']
            user_type = decoded_token.get('type')
            
            if user_type == 'student':
                user = Student.query.get(int(user_id))
                if user and user.is_active and user.is_verified:
                    return True, {"user": user.to_dict(), "type": "student"}
            elif user_type == 'admin':
                user = Admin.query.get(int(user_id))
                if user and user.is_active:
                    return True, {"user": user.to_dict(), "type": "admin"}
            
            return False, {}
            
        except Exception:
            return False, {}
    
    def generate_dustbin_id(self) -> str:
        """
        Generate unique dustbin ID.
        
        Returns:
            str: Unique dustbin identifier
            
        TODO: Implement more sophisticated ID generation
        TODO: Add checksum validation for dustbin IDs
        """
        return str(uuid.uuid4())
