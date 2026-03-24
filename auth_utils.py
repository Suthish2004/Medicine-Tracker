"""
Authentication utilities for password hashing, token generation, and email verification
"""

import secrets
import string
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import session, redirect, url_for, request, make_response
from datetime import datetime, timedelta
import hashlib

class AuthUtils:
    """Utilities for authentication and security"""
    
    @staticmethod
    def hash_password(password):
        """Hash a password using werkzeug security"""
        return generate_password_hash(password, method='pbkdf2:sha256')
    
    @staticmethod
    def verify_password(password_hash, password):
        """Verify a password against its hash"""
        return check_password_hash(password_hash, password)
    
    @staticmethod
    def generate_token(length=32):
        """Generate a random secure token"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength
        Requirements:
        - Minimum 8 characters
        - At least one uppercase letter
        - At least one lowercase letter 
        - At least one digit
        """
        errors = []
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        if not any(c.isupper() for c in password):
            errors.append("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in password):
            errors.append("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in password):
            errors.append("Password must contain at least one digit")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_email(email):
        """Basic email validation"""
        invalid_chars = ['<', '>', '"', "'", ' ', '\n', '\t']
        if any(char in email for char in invalid_chars):
            return False
        if '@' not in email or '.' not in email.split('@')[1]:
            return False
        return True
    
    @staticmethod
    def validate_phone(phone):
        """Validate and format phone number"""
        # Remove spaces and special characters
        cleaned = ''.join(c for c in phone if c.isdigit())
        
        if len(cleaned) >= 10:
            # Add +91 prefix if it's an Indian number
            if not cleaned.startswith('91'):
                cleaned = '91' + cleaned[-10:]
            return '+' + cleaned
        return None
    
    @staticmethod
    def validate_username(username):
        """Validate username format"""
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        if len(username) > 50:
            return False, "Username must be less than 50 characters"
        
        # Only alphanumeric and underscores allowed
        if not all(c.isalnum() or c == '_' for c in username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        return True, ""
    
    @staticmethod
    def hash_email_for_token(email):
        """Create a hash of email for email verification"""
        return hashlib.sha256(email.encode()).hexdigest()


def login_required(f):
    """
    Decorator to require user login
    Checks session for user_id
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def require_no_cache(f):
    """
    Decorator to prevent caching of protected pages
    Prevents back-button access after logout
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        response = make_response(f(*args, **kwargs))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, public, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    return decorated_function
