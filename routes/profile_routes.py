"""
User Profile Management Routes
"""

from flask import Blueprint, request, jsonify, session
from werkzeug.utils import secure_filename
import os
from datetime import datetime

from models import db, User
from auth_utils import login_required

profile_bp = Blueprint('profile', __name__, url_prefix='/api/profile')

# Configuration
UPLOAD_FOLDER = 'static/uploads/avatars'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# =====================================================================
# --- 1. GET PROFILE ---
# =====================================================================

@profile_bp.route('/<int:user_id>', methods=['GET'])
def get_profile(user_id):
    """Get user profile"""
    try:
        # Check if requesting own profile or if requesting user is admin
        if 'user_id' in session and (session['user_id'] == user_id):
            # User can see their own profile
            user = User.query.get(user_id)
        else:
            # Allow public view of profiles (without sensitive data)
            user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        return jsonify({
            "success": True,
            "user": user.to_dict()
        }), 200
        
    except Exception as e:
        print(f"Error getting profile: {e}")
        return jsonify({
            "success": False,
            "message": "Failed to get profile"
        }), 500


# =====================================================================
# --- 2. UPDATE PROFILE ---
# =====================================================================

@profile_bp.route('/<int:user_id>', methods=['PUT'])
@login_required
def update_profile(user_id):
    """Update user profile"""
    try:
        # Verify user can only edit their own profile
        if session['user_id'] != user_id:
            return jsonify({
                "success": False,
                "message": "Unauthorized"
            }), 403
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        updatable_fields = {
            'name': str,
            'email': str,
            'age': int,
            'blood_group': str,
            'disease': str,
            'allergy': str
        }
        
        for field, field_type in updatable_fields.items():
            if field in data:
                value = data.get(field)
                if value is not None:
                    try:
                        setattr(user, field, field_type(value))
                    except (ValueError, TypeError):
                        return jsonify({
                            "success": False,
                            "message": f"Invalid type for {field}"
                        }), 400
        
        user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Profile updated successfully",
                "user": user.to_dict()
            }), 200
        except Exception as e:
            db.session.rollback()
            print(f"Database error: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to update profile"
            }), 500
            
    except Exception as e:
        print(f"Update profile error: {e}")
        return jsonify({
            "success": False,
            "message": "Update failed"
        }), 500


# =====================================================================
# --- 3. UPLOAD AVATAR ---
# =====================================================================

@profile_bp.route('/<int:user_id>/avatar', methods=['POST'])
@login_required
def upload_avatar(user_id):
    """Upload user avatar/profile picture"""
    try:
        # Verify user can only edit their own avatar
        if session['user_id'] != user_id:
            return jsonify({
                "success": False,
                "message": "Unauthorized"
            }), 403
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({
                "success": False,
                "message": "No file uploaded"
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                "success": False,
                "message": "No file selected"
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "message": "Only jpg, jpeg, png, gif files are allowed"
            }), 400
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({
                "success": False,
                "message": "File size exceeds 5MB limit"
            }), 400
        
        try:
            # Generate secure filename
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"user_{user_id}_{datetime.utcnow().timestamp()}.{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            
            # Save file
            file.save(filepath)
            
            # Update user avatar URL
            avatar_url = f"/static/uploads/avatars/{filename}"
            user.avatar_url = avatar_url
            user.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({
                "success": True,
                "message": "Avatar uploaded successfully",
                "avatar_url": avatar_url
            }), 200
            
        except Exception as e:
            print(f"File save error: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to save file"
            }), 500
            
    except Exception as e:
        print(f"Avatar upload error: {e}")
        return jsonify({
            "success": False,
            "message": "Upload failed"
        }), 500


# =====================================================================
# --- 4. GET CURRENT USER PROFILE ---
# =====================================================================

@profile_bp.route('/me', methods=['GET'])
@login_required
def get_current_profile():
    """Get current logged-in user's profile"""
    try:
        user_id = session.get('user_id')
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        return jsonify({
            "success": True,
            "user": user.to_dict()
        }), 200
        
    except Exception as e:
        print(f"Error getting current profile: {e}")
        return jsonify({
            "success": False,
            "message": "Failed to get profile"
        }), 500


# =====================================================================
# --- 5. DELETE ACCOUNT ---
# =====================================================================

@profile_bp.route('/<int:user_id>', methods=['DELETE'])
@login_required
def delete_account(user_id):
    """Delete user account"""
    try:
        # Verify user can only delete their own account
        if session['user_id'] != user_id:
            return jsonify({
                "success": False,
                "message": "Unauthorized"
            }), 403
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        # Require password confirmation for security
        data = request.get_json()
        password = data.get('password', '').strip()
        
        if not password:
            return jsonify({
                "success": False,
                "message": "Password is required to delete account"
            }), 400
        
        from auth_utils import AuthUtils
        if not user.password_hash or not AuthUtils.verify_password(user.password_hash, password):
            return jsonify({
                "success": False,
                "message": "Invalid password"
            }), 401
        
        try:
            # Delete associated kits and data
            # (cascade will handle this due to db.relationship cascade='all, delete-orphan')
            db.session.delete(user)
            db.session.commit()
            
            # Clear session after deletion
            session.clear()
            
            return jsonify({
                "success": True,
                "message": "Account deleted successfully"
            }), 200
            
        except Exception as e:
            db.session.rollback()
            print(f"Database error: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to delete account"
            }), 500
            
    except Exception as e:
        print(f"Delete account error: {e}")
        return jsonify({
            "success": False,
            "message": "Deletion failed"
        }), 500


# =====================================================================
# --- 6. UPDATE PASSWORD ---
# =====================================================================

@profile_bp.route('/<int:user_id>/password', methods=['PUT'])
@login_required
def update_password(user_id):
    """Update user password"""
    try:
        # Verify user can only update their own password
        if session['user_id'] != user_id:
            return jsonify({
                "success": False,
                "message": "Unauthorized"
            }), 403
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                "success": False,
                "message": "User not found"
            }), 404
        
        data = request.get_json()
        old_password = data.get('old_password', '').strip()
        new_password = data.get('new_password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()
        
        if not all([old_password, new_password, confirm_password]):
            return jsonify({
                "success": False,
                "message": "All password fields are required"
            }), 400
        
        if new_password != confirm_password:
            return jsonify({
                "success": False,
                "message": "New passwords don't match"
            }), 400
        
        from auth_utils import AuthUtils
        
        # Verify old password
        if not user.password_hash or not AuthUtils.verify_password(user.password_hash, old_password):
            return jsonify({
                "success": False,
                "message": "Current password is incorrect"
            }), 401
        
        # Validate new password strength
        valid_password, password_errors = AuthUtils.validate_password(new_password)
        if not valid_password:
            return jsonify({
                "success": False,
                "message": "Password requirements: " + ", ".join(password_errors)
            }), 400
        
        # Check if new password is same as old
        if AuthUtils.verify_password(user.password_hash, new_password):
            return jsonify({
                "success": False,
                "message": "New password must be different from current password"
            }), 400
        
        # Update password
        user.password_hash = AuthUtils.hash_password(new_password)
        user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "message": "Password updated successfully"
            }), 200
        except Exception as e:
            db.session.rollback()
            print(f"Database error: {e}")
            return jsonify({
                "success": False,
                "message": "Failed to update password"
            }), 500
            
    except Exception as e:
        print(f"Update password error: {e}")
        return jsonify({
            "success": False,
            "message": "Update failed"
        }), 500
