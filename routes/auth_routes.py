"""
Enhanced Authentication Routes
Supports: phone login, email login, username login, password login, remember me, email verification
"""

from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from datetime import datetime, timedelta
from functools import wraps
import secrets
from sqlalchemy import or_

from models import db, User
from auth_utils import AuthUtils, login_required, require_no_cache

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# =====================================================================
# --- 1. ENHANCED REGISTRATION ---
# =====================================================================

@auth_bp.route('/register-v2', methods=['POST'])
def register_v2():
    """
    Simplified registration with username, phone, optional email, and password
    Request body:
    {
        "username": "john_doe",
        "phone": "+919876543210",
        "password": "SecurePass123",
        "email": "john@example.com"  // optional
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        phone = data.get('phone', '').strip()
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        email = data.get('email', '').strip() if data.get('email') else ''
        
        if not all([phone, username, password]):
            return jsonify({
                "success": False,
                "message": "Username, phone, and password are required"
            }), 400
        
        # Validate email format if provided
        if email and not AuthUtils.validate_email(email):
            return jsonify({
                "success": False,
                "message": "Invalid email format"
            }), 400
        
        # Validate phone format
        formatted_phone = AuthUtils.validate_phone(phone)
        if not formatted_phone:
            return jsonify({
                "success": False,
                "message": "Invalid phone format"
            }), 400
        
        # Validate username format
        valid_username, username_error = AuthUtils.validate_username(username)
        if not valid_username:
            return jsonify({
                "success": False,
                "message": username_error
            }), 400
        
        # Validate password strength
        valid_password, password_errors = AuthUtils.validate_password(password)
        if not valid_password:
            return jsonify({
                "success": False,
                "message": "Password requirements: " + ", ".join(password_errors)
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter(
            (User.phone == formatted_phone) |
            (User.username == username)
        ).first()
        
        if existing_user:
            conflict_field = None
            if existing_user.phone == formatted_phone:
                conflict_field = "Phone number"
            else:
                conflict_field = "Username"
            
            return jsonify({
                "success": False,
                "message": f"{conflict_field} already exists"
            }), 400
        
        # Check if email already exists (only if provided)
        if email and User.query.filter_by(email=email).first():
            return jsonify({
                "success": False,
                "message": "Email already registered"
            }), 400
        
        # Create new user
        password_hash = AuthUtils.hash_password(password)
        email_verification_token = AuthUtils.generate_token() if email else None
        
        new_user = User(
            phone=formatted_phone,
            username=username,
            email=email if email else None,
            password_hash=password_hash,
            name=username,  # Use username as default name
            email_verification_token=email_verification_token,
            email_verified=True,  # Auto-verify emails during registration
            created_at=datetime.utcnow()
        )
        
        try:
            db.session.add(new_user)
            db.session.commit()
            
            # TODO: Send verification email if email provided
            # if email:
            #     send_verification_email(email, email_verification_token)
            
            return jsonify({
                "success": True,
                "message": "Registration successful!" if not email else "Registration successful. Please verify your email.",
                "user": {
                    "id": new_user.id,
                    "phone": new_user.phone,
                    "username": new_user.username,
                    "email": new_user.email
                },
                "email_verification_required": bool(email)
            }), 201
            
        except Exception as e:
            db.session.rollback()
            print(f"Database error: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to create user"
            }), 500
            
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({
            "success": False,
            "message": "Registration failed"
        }), 500


# =====================================================================
# --- 2. ENHANCED LOGIN (Phone/Email/Username + Password) ---
# =====================================================================

@auth_bp.route('/login-v2', methods=['POST'])
def login_v2():
    """
    Enhanced login supporting phone, email, or username with password
    Request body:
    {
        "identifier": "john@example.com",  // email, phone, or username
        "password": "SecurePass123",
        "remember_me": true
    }
    """
    try:
        data = request.get_json()
        identifier = data.get('identifier', '').strip()
        password = data.get('password', '').strip()
        remember_me = data.get('remember_me', False)
        
        if not identifier or not password:
            return jsonify({
                "success": False,
                "message": "Identifier and password are required"
            }), 400
        
        # Try to normalize identifier if it looks like a phone number
        normalized_phone = None
        if identifier.replace('+', '').replace(' ', '').replace('-', '').replace('(', '').replace(')', '').isdigit():
            normalized_phone = AuthUtils.validate_phone(identifier)
        
        # Try to find user by email, username, or phone
        filters = [
            User.email == identifier,
            User.username == identifier,
            User.phone == identifier
        ]
        
        # If identifier is a phone number, try normalized version too
        if normalized_phone:
            filters.append(User.phone == normalized_phone)
        
        user = User.query.filter(or_(*filters)).first()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "Invalid credentials"
            }), 401
        
        if not user.password_hash:
            return jsonify({
                "success": False,
                "message": "This account hasn't set up password login yet"
            }), 401
        
        # Verify password
        if not AuthUtils.verify_password(user.password_hash, password):
            return jsonify({
                "success": False,
                "message": "Invalid credentials"
            }), 401
        
        # Check email verification only if user has an email and is logging in with email
        if user.email and user.email == identifier and not user.email_verified:
            return jsonify({
                "success": False,
                "message": "Please verify your email before logging in",
                "requires_verification": True,
                "user_id": user.id
            }), 403
        
        # Update last login time
        user.last_login = datetime.utcnow()
        
        # Generate or update remember token if requested
        if remember_me:
            user.remember_token = AuthUtils.generate_token()
            remember_token_value = user.remember_token
        else:
            remember_token_value = None
        
        try:
            db.session.commit()
        except Exception as e:
            print(f"Error updating user: {e}")
        
        # Set session
        session['user_id'] = user.id
        session['phone'] = user.phone
        session['email'] = user.email
        session['username'] = user.username
        session['name'] = user.name
        session.permanent = remember_me
        if remember_me:
            session.permanent_lifetime = timedelta(days=30)
        
        return jsonify({
            "success": True,
            "message": "Login successful",
            "user": user.to_dict(),
            "remember_token": remember_token_value
        }), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({
            "success": False,
            "message": "Login failed"
        }), 500


# =====================================================================
# --- 3. PHONE-ONLY LOGIN (Legacy support) ---
# =====================================================================

@auth_bp.route('/login-phone', methods=['POST'])
def login_phone():
    """
    Phone-only login (backward compatible)
    Auto-creates account with phone only
    Request body: {"phone": "+919876543210"}
    """
    try:
        data = request.get_json()
        phone = data.get('phone', '').strip()
        
        if not phone:
            return jsonify({
                "success": False,
                "message": "Phone is required"
            }), 400
        
        # Format phone
        formatted_phone = AuthUtils.validate_phone(phone)
        if not formatted_phone:
            return jsonify({
                "success": False,
                "message": "Invalid phone format"
            }), 400
        
        # Find or create user
        user = User.query.filter_by(phone=formatted_phone).first()
        
        if not user:
            # Auto-create user with just phone
            user = User(
                phone=formatted_phone,
                name="User",
                email_verified=True  # Phone-only users don't need email verification
            )
            try:
                db.session.add(user)
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                print(f"Error creating user: {e}")
                return jsonify({
                    "success": False,
                    "message": "Failed to create user"
                }), 500
        
        # Update last login
        user.last_login = datetime.utcnow()
        try:
            db.session.commit()
        except:
            pass
        
        # Set session
        session['user_id'] = user.id
        session['phone'] = user.phone
        session['email'] = user.email or ''
        session['username'] = user.username or 'User'
        session['name'] = user.name or 'User'
        
        return jsonify({
            "success": True,
            "message": "Login successful",
            "user": user.to_dict(),
            "is_new_user": not user.username  # New users won't have username
        }), 200
        
    except Exception as e:
        print(f"Phone login error: {e}")
        return jsonify({
            "success": False,
            "message": "Login failed"
        }), 500


# =====================================================================
# --- 4. EMAIL VERIFICATION ---
# =====================================================================

@auth_bp.route('/verify-email', methods=['POST'])
def verify_email():
    """
    Verify email with token
    Request body: {"user_id": 123, "token": "verification_token"}
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        token = data.get('token', '').strip()
        
        if not user_id or not token:
            return jsonify({
                "success": False,
                "message": "User ID and token are required"
            }), 400
        
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        if user.email_verification_token != token:
            return jsonify({
                "success": False,
                "message": "Invalid verification token"
            }), 400
        
        # Mark email as verified
        user.email_verified = True
        user.email_verification_token = None
        
        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Email verified successfully"
            }), 200
        except Exception as e:
            db.session.rollback()
            print(f"Error verifying email: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to verify email"
            }), 500
            
    except Exception as e:
        print(f"Email verification error: {e}")
        return jsonify({
            "success": False,
            "message": "Verification failed"
        }), 500


# =====================================================================
# --- 5. CHECK LOGIN STATUS ---
# =====================================================================

@auth_bp.route('/status', methods=['GET'])
def check_status():
    """Check if user is logged in"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            return jsonify({
                "success": True,
                "is_logged_in": True,
                "user": user.to_dict()
            }), 200
    
    return jsonify({
        "success": True,
        "is_logged_in": False
    }), 200


# =====================================================================
# --- 6. LOGOUT ---
# =====================================================================

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Logout - clear session"""
    user_id = session.get('user_id')
    session.clear()
    
    return jsonify({
        "success": True,
        "message": "Logged out successfully"
    }), 200


# =====================================================================
# --- 7. PASSWORD RESET ---
# =====================================================================

@auth_bp.route('/request-password-reset', methods=['POST'])
def request_password_reset():
    """
    Request password reset by email
    Request body: {"email": "user@example.com"}
    """
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({
                "success": False,
                "message": "Email is required"
            }), 400
        
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Don't reveal if email exists (security best practice)
            return jsonify({
                "success": True,
                "message": "If email exists, reset link has been sent"
            }), 200
        
        # Generate reset token
        reset_token = AuthUtils.generate_token()
        user.password_reset_token = reset_token
        
        try:
            db.session.commit()
            
            # TODO: Send reset email with token
            # send_password_reset_email(email, reset_token)
            
            return jsonify({
                "success": True,
                "message": "If email exists, reset link has been sent"
            }), 200
            
        except Exception as e:
            db.session.rollback()
            print(f"Error generating reset token: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to process request"
            }), 500
            
    except Exception as e:
        print(f"Password reset request error: {e}")
        return jsonify({
            "success": False,
            "message": "Request failed"
        }), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """
    Reset password with token
    Request body: {"token": "reset_token", "new_password": "NewPass123"}
    """
    try:
        data = request.get_json()
        token = data.get('token', '').strip()
        new_password = data.get('new_password', '').strip()
        
        if not token or not new_password:
            return jsonify({
                "success": False,
                "message": "Token and new password are required"
            }), 400
        
        user = User.query.filter_by(password_reset_token=token).first()
        
        if not user:
            return jsonify({
                "success": False,
                "message": "Invalid or expired token"
            }), 400
        
        # Validate password strength
        valid_password, password_errors = AuthUtils.validate_password(new_password)
        if not valid_password:
            return jsonify({
                "success": False,
                "message": "Password requirements: " + ", ".join(password_errors)
            }), 400
        
        # Update password
        user.password_hash = AuthUtils.hash_password(new_password)
        user.password_reset_token = None
        
        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Password reset successfully"
            }), 200
        except Exception as e:
            db.session.rollback()
            print(f"Error resetting password: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to reset password"
            }), 500
            
    except Exception as e:
        print(f"Password reset error: {e}")
        return jsonify({
            "success": False,
            "message": "Reset failed"
        }), 500
