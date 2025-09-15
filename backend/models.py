"""
Smart Waste Management Portal - Database Models

This module defines SQLAlchemy models for the waste management system.
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Student(db.Model):
    """
    Student model for user authentication and tracking.
    
    TODO: Add email validation
    TODO: Implement OTP verification system
    TODO: Add Google OAuth integration
    """
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=True)  # For email/password auth
    google_id = db.Column(db.String(100), unique=True, nullable=True)  # For Google OAuth
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    scans = db.relationship('WasteScan', backref='student', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Set password hash for the student."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash."""
        return check_password_hash(self.password_hash, password)
    
    @property
    def total_scans(self):
        """Get total number of scans for this student."""
        return len(self.scans)
    
    @property
    def total_points(self):
        """Get total points earned by this student."""
        return sum(scan.points_awarded for scan in self.scans)
    
    def to_dict(self):
        """Convert student to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'phone': self.phone,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'total_scans': self.total_scans,
            'total_points': self.total_points
        }


class Dustbin(db.Model):
    """
    Dustbin model for tracking waste disposal containers.
    
    TODO: Add location coordinates
    TODO: Implement dustbin capacity tracking
    TODO: Add maintenance schedule fields
    """
    __tablename__ = 'dustbins'
    
    id = db.Column(db.String(36), primary_key=True)  # UUID format
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    dustbin_type = db.Column(db.String(50), nullable=False, default='general')  # general, recyclable, organic
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    capacity = db.Column(db.Integer, nullable=True)  # In liters
    current_level = db.Column(db.Integer, default=0, nullable=False)  # Percentage filled
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_emptied = db.Column(db.DateTime, nullable=True)
    qr_code_path = db.Column(db.String(500), nullable=True)  # Path to QR code image
    
    # Relationships
    scans = db.relationship('WasteScan', backref='dustbin', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert dustbin to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'location': self.location,
            'description': self.description,
            'dustbin_type': self.dustbin_type,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'capacity': self.capacity,
            'current_level': self.current_level,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_emptied': self.last_emptied.isoformat() if self.last_emptied else None,
            'scan_count': len(self.scans),
            'qr_code_path': self.qr_code_path
        }


class WasteScan(db.Model):
    """
    WasteScan model for tracking waste disposal events.
    
    TODO: Add waste type classification
    TODO: Implement photo capture for verification
    TODO: Add carbon footprint calculation
    """
    __tablename__ = 'waste_scans'
    
    id = db.Column(db.Integer, primary_key=True)
    dustbin_id = db.Column(db.String(36), db.ForeignKey('dustbins.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    waste_type = db.Column(db.String(50), nullable=True)  # organic, plastic, paper, metal, etc.
    estimated_weight = db.Column(db.Float, nullable=True)  # In kg
    points_awarded = db.Column(db.Integer, default=1, nullable=False)
    photo_path = db.Column(db.String(500), nullable=True)  # Path to verification photo
    ip_address = db.Column(db.String(45), nullable=True)  # For tracking/security
    user_agent = db.Column(db.String(500), nullable=True)  # For tracking/security
    is_verified = db.Column(db.Boolean, default=True, nullable=False)
    
    # Index for faster leaderboard queries
    __table_args__ = (
        db.Index('idx_student_timestamp', 'student_id', 'timestamp'),
        db.Index('idx_dustbin_timestamp', 'dustbin_id', 'timestamp'),
    )
    
    def to_dict(self):
        """Convert scan to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'dustbin_id': self.dustbin_id,
            'student_id': self.student_id,
            'timestamp': self.timestamp.isoformat(),
            'waste_type': self.waste_type,
            'estimated_weight': self.estimated_weight,
            'points_awarded': self.points_awarded,
            'photo_path': self.photo_path,
            'is_verified': self.is_verified,
            'dustbin_location': self.dustbin.location if self.dustbin else None,
            'student_name': self.student.name if self.student else None
        }


class Admin(db.Model):
    """
    Admin model for system administration.
    
    TODO: Implement role-based permissions
    TODO: Add audit logging for admin actions
    TODO: Add multi-factor authentication
    """
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), nullable=False, default='admin')  # admin, super_admin
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=True)
    
    def set_password(self, password):
        """Set password hash for the admin."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash."""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert admin to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class OTPVerification(db.Model):
    """
    OTP verification model for email-based authentication.
    
    TODO: Add rate limiting for OTP requests
    TODO: Implement SMS OTP as alternative
    TODO: Add blacklist for suspicious activity
    """
    __tablename__ = 'otp_verifications'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    otp_code = db.Column(db.String(6), nullable=False)
    purpose = db.Column(db.String(50), nullable=False)  # registration, login, password_reset
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ip_address = db.Column(db.String(45), nullable=True)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    
    def is_expired(self):
        """Check if OTP has expired."""
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self):
        """Convert OTP to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'email': self.email,
            'purpose': self.purpose,
            'expires_at': self.expires_at.isoformat(),
            'is_used': self.is_used,
            'created_at': self.created_at.isoformat(),
            'attempts': self.attempts
        }
