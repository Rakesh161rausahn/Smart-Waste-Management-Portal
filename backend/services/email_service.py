"""
Email Service for Smart Waste Management Portal

This service handles email notifications including OTP verification.
"""

import os
import random
import string
from datetime import datetime, timedelta
from flask import current_app
from flask_mail import Mail, Message
from typing import Optional


class EmailService:
    """
    Service for sending email notifications and OTP verification.
    
    TODO: Add email templates with HTML formatting
    TODO: Implement email queuing for high volume
    TODO: Add email tracking and analytics
    """
    
    def __init__(self, app=None):
        """
        Initialize email service.
        
        Args:
            app: Flask application instance
        """
        self.mail = Mail()
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize email service with Flask app."""
        self.mail.init_app(app)
    
    def generate_otp(self, length: int = 6) -> str:
        """
        Generate random OTP code.
        
        Args:
            length (int): Length of OTP code
            
        Returns:
            str: Generated OTP code
            
        TODO: Implement cryptographically secure OTP generation
        TODO: Add option for alphanumeric OTPs
        """
        return ''.join(random.choices(string.digits, k=length))
    
    def send_otp_email(self, email: str, otp: str, purpose: str = "verification") -> bool:
        """
        Send OTP verification email.
        
        Args:
            email (str): Recipient email address
            otp (str): OTP code to send
            purpose (str): Purpose of OTP (registration, login, etc.)
            
        Returns:
            bool: True if email was sent successfully
            
        TODO: Add HTML email templates
        TODO: Implement email delivery confirmation
        """
        try:
            subject = f"Smart Waste Portal - {purpose.title()} Code"
            
            body = f"""
Hello,

Your verification code for Smart Waste Management Portal is: {otp}

This code will expire in 10 minutes.

If you did not request this code, please ignore this email.

Best regards,
Smart Waste Management Team
            """
            
            msg = Message(
                subject=subject,
                recipients=[email],
                body=body,
                sender=current_app.config.get('MAIL_USERNAME')
            )
            
            self.mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Failed to send OTP email: {str(e)}")
            return False
    
    def send_welcome_email(self, email: str, name: str) -> bool:
        """
        Send welcome email to new users.
        
        Args:
            email (str): Recipient email address
            name (str): User's name
            
        Returns:
            bool: True if email was sent successfully
            
        TODO: Create attractive HTML welcome template
        TODO: Include onboarding instructions
        """
        try:
            subject = "Welcome to Smart Waste Management Portal!"
            
            body = f"""
Hello {name},

Welcome to the Smart Waste Management Portal! 🌱

Your account has been successfully created. You can now:
- Scan QR codes on dustbins to log waste disposal
- Track your recycling progress
- Compete on the leaderboard
- Earn rewards for sustainable practices

Start making a difference today by scanning your first dustbin!

Best regards,
Smart Waste Management Team
            """
            
            msg = Message(
                subject=subject,
                recipients=[email],
                body=body,
                sender=current_app.config.get('MAIL_USERNAME')
            )
            
            self.mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Failed to send welcome email: {str(e)}")
            return False
    
    def send_leaderboard_notification(self, email: str, name: str, position: int, points: int) -> bool:
        """
        Send leaderboard position notification.
        
        Args:
            email (str): Recipient email address
            name (str): User's name
            position (int): Current leaderboard position
            points (int): Total points earned
            
        Returns:
            bool: True if email was sent successfully
            
        TODO: Add weekly/monthly leaderboard summaries
        TODO: Include achievement badges in notifications
        """
        try:
            subject = f"Leaderboard Update - You're #{position}!"
            
            body = f"""
Hello {name},

Great news! You're currently ranked #{position} on the Smart Waste Management leaderboard!

Your current stats:
- Position: #{position}
- Total Points: {points}
- Total Waste Disposals: {points}  # Assuming 1 point per disposal

Keep up the excellent work and continue making a positive environmental impact!

Best regards,
Smart Waste Management Team
            """
            
            msg = Message(
                subject=subject,
                recipients=[email],
                body=body,
                sender=current_app.config.get('MAIL_USERNAME')
            )
            
            self.mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Failed to send leaderboard notification: {str(e)}")
            return False
    
    def send_admin_alert(self, subject: str, message: str, admin_emails: list) -> bool:
        """
        Send alert email to administrators.
        
        Args:
            subject (str): Email subject
            message (str): Alert message
            admin_emails (list): List of admin email addresses
            
        Returns:
            bool: True if email was sent successfully
            
        TODO: Add severity levels for different alert types
        TODO: Implement email throttling for repeated alerts
        """
        try:
            full_subject = f"[ALERT] Smart Waste Portal - {subject}"
            
            body = f"""
SYSTEM ALERT

{message}

Timestamp: {datetime.utcnow().isoformat()}

Please review and take appropriate action if necessary.

Smart Waste Management System
            """
            
            msg = Message(
                subject=full_subject,
                recipients=admin_emails,
                body=body,
                sender=current_app.config.get('MAIL_USERNAME')
            )
            
            self.mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Failed to send admin alert: {str(e)}")
            return False
