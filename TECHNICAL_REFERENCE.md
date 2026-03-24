# 🔧 Technical Reference Guide - Architecture & Implementation

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Authentication Flow](#authentication-flow)
3. [API Reference](#api-reference)
4. [Database Schema](#database-schema)
5. [Code Examples](#code-examples)
6. [Integration Guide](#integration-guide)
7. [Troubleshooting](#troubleshooting)

---

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (UI)                          │
├─────────────────────────────────────────────────────────────┤
│  - login-v2.html      (Login interface)                    │
│  - register-v2.html   (Registration interface)             │
│  - profile-edit.html  (Profile management)                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   API Layer (Flask)                         │
├─────────────────────────────────────────────────────────────┤
│  Blueprint Routes:                                          │
│  - auth_bp         (/api/auth/*)                           │
│  - profile_bp      (/api/profile/*)                        │
│  - health_bp       (/api/health/*)                         │
│  - medicine_bp     (/api/medicine/*)                       │
│  - kit_bp          (/api/kit/*)                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Business Logic Layer                           │
├─────────────────────────────────────────────────────────────┤
│  - auth_utils.py   (Security functions)                    │
│  - models.py       (Data models)                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│            Data Layer (SQLAlchemy/SQLite)                  │
├─────────────────────────────────────────────────────────────┤
│  Database:                                                  │
│  - Users (kit_users)                                       │
│  - Medicines (medicines)                                   │
│  - Kits (kits)                                             │
│  - KitItems (kit_items)                                    │
└─────────────────────────────────────────────────────────────┘
```

### File Organization

```
d:\downloads\suthish\
├── app.py                          # Main Flask app
├── models.py                       # SQLAlchemy models
├── auth_utils.py                   # Security utilities
├── routes/
│   ├── auth_routes.py             # Auth endpoints
│   ├── profile_routes.py           # Profile endpoints
│   ├── health_routes.py            # Health endpoints
│   └── ...
├── templates/user/
│   ├── login-v2.html              # Enhanced login
│   ├── register-v2.html           # Enhanced registration
│   ├── profile-edit.html          # Profile management
│   └── ...
├── static/
│   ├── uploads/avatars/           # Avatar storage
│   └── ...
└── medicine_kit.db                # SQLite database
```

---

## Authentication Flow

### Registration Flow

```
User fills form
    ↓
Submit to /api/auth/register-v2 (POST)
    ↓
Validate input
├── Email format
├── Phone format
├── Username format (3-50 chars, alphanumeric + _)
└── Password strength (8+ chars, uppercase, lowercase, digit)
    ↓
Check duplicates
├── Email exists?
├── Username exists?
└── Phone exists?
    ↓
Hash password (PBKDF2 SHA-256)
    ↓
Generate email verification token
    ↓
Create User in database
    ↓
Return success response
    ↓
User clicks email verification link
    ↓
POST /api/auth/verify-email with token
    ↓
Mark email_verified = True
    ↓
User can now login
```

### Login Flow

```
User enters identifier + password
    ↓
POST /api/auth/login-v2
    ↓
Find user by email/username/phone
    ↓
User not found?
└── Return "Invalid credentials" (generic)
    ↓
User found - verify password
    ↓
AuthUtils.verify_password(user.password_hash, password)
    ↓
Password incorrect?
└── Return "Invalid credentials"
    ↓
Password correct - check email verification
    ↓
Email not verified?
└── Return 403 with requires_verification flag
    ↓
Email verified - update last_login
    ↓
Generate or update remember_token if requested
    ↓
Set session variables
├── user_id
├── phone
├── email
├── username
└── name
    ↓
If remember_me = true:
├── Set session.permanent = True
└── Set session lifetime = 30 days
    ↓
Return user data + remember_token
    ↓
Frontend redirects to /category
```

### Profile Update Flow

```
User on /profile page
    ↓
Load profile via GET /api/profile/me
    ↓
Populate form with current data
    ↓
User edits fields
    ↓
Submit form
    ↓
PUT /api/profile/<user_id>
    ↓
Verify request.user_id == target user_id
    ↓
Permission denied?
└── Return 403 Unauthorized
    ↓
Update allowed fields
├── name
├── age
├── blood_group
├── disease
└── allergy
    ↓
Save to database
    ↓
Return updated user object
    ↓
Frontend shows success message
```

### Password Change Flow

```
User on /profile → Security tab
    ↓
Enter current password
Enter new password
Confirm new password
    ↓
Submit form
    ↓
PUT /api/profile/<user_id>/password
    ↓
Verify old password matches
    ↓
Old password incorrect?
└── Return 401 Unauthorized
    ↓
Validate new password strength
    ↓
Check new != old password
    ↓
Hash new password
    ↓
Save to database
    ↓
Return success
    ↓
User can login with new password
```

---

## API Reference

### Authentication Endpoints

#### POST /api/auth/register-v2
Register new user with email and password

**Request:**
```json
{
  "phone": "+919876543210",
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123",
  "name": "John Doe",
  "age": 30,
  "blood_group": "O+",
  "disease": "Diabetes",
  "allergy": "Penicillin"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Registration successful. Please verify your email.",
  "user": {
    "id": 1,
    "phone": "+919876543210",
    "username": "john_doe",
    "email": "john@example.com",
    "name": "John Doe"
  },
  "email_verification_required": true
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "Email already exists"
}
```

---

#### POST /api/auth/login-v2
Login with email/username/phone and password

**Request:**
```json
{
  "identifier": "john_doe",
  "password": "SecurePass123",
  "remember_me": true
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "user": {
    "id": 1,
    "phone": "+919876543210",
    "username": "john_doe",
    "email": "john@example.com",
    "name": "John Doe",
    "avatar_url": "/static/uploads/avatars/user_1_123456.jpg",
    "email_verified": true,
    "blood_group": "O+",
    "disease": "Diabetes",
    "age": 30,
    "created_at": "2026-03-23T10:30:00",
    "last_login": "2026-03-23T10:35:00"
  },
  "remember_token": "token_string_here"
}
```

**Error Response (401):**
```json
{
  "success": false,
  "message": "Invalid credentials"
}
```

---

#### POST /api/auth/login-phone
Legacy phone-only login

**Request:**
```json
{
  "phone": "+919876543210"
}
```

**Response (200):**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "phone": "+919876543210",
    "username": null,
    "email": null,
    "name": "User"
  },
  "is_new_user": false
}
```

---

#### POST /api/auth/verify-email
Verify user email with token

**Request:**
```json
{
  "user_id": 1,
  "token": "verification_token_string"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Email verified successfully"
}
```

---

#### POST /api/auth/logout
Logout current user

**Response (200):**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

### Profile Endpoints

#### GET /api/profile/me
Get current user's profile

**Response (200):**
```json
{
  "success": true,
  "user": { ... }
}
```

---

#### GET /api/profile/<user_id>
Get user profile by ID

**Response (200):**
```json
{
  "success": true,
  "user": { ... }
}
```

---

#### PUT /api/profile/<user_id>
Update user profile

**Request:**
```json
{
  "name": "John Updated",
  "age": 35,
  "blood_group": "AB+",
  "disease": "Hypertension",
  "allergy": "Aspirin"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "user": { ... }
}
```

---

#### POST /api/profile/<user_id>/avatar
Upload avatar/profile picture

**Request:**
- Form-data with file field "file"
- Accepted: jpg, jpeg, png, gif
- Max size: 5MB

**Response (200):**
```json
{
  "success": true,
  "message": "Avatar uploaded successfully",
  "avatar_url": "/static/uploads/avatars/user_1_123456.jpg"
}
```

---

#### PUT /api/profile/<user_id>/password
Change password

**Request:**
```json
{
  "old_password": "CurrentPass123",
  "new_password": "NewPass456",
  "confirm_password": "NewPass456"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Password updated successfully"
}
```

---

#### DELETE /api/profile/<user_id>
Delete user account

**Request:**
```json
{
  "password": "UserPassword123"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Account deleted successfully"
}
```

---

## Database Schema

### User Table (kit_users)

```sql
CREATE TABLE kit_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone VARCHAR(20) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255),
    avatar_url VARCHAR(500),
    email_verified BOOLEAN DEFAULT 0,
    email_verification_token VARCHAR(255),
    password_reset_token VARCHAR(255),
    remember_token VARCHAR(255),
    disease TEXT,
    allergy TEXT,
    blood_group VARCHAR(10),
    age INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME
);

CREATE INDEX idx_phone ON kit_users(phone);
CREATE INDEX idx_username ON kit_users(username);
CREATE INDEX idx_email ON kit_users(email);
```

### User Model (SQLAlchemy)

```python
class User(db.Model):
    __tablename__ = 'kit_users'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Authentication
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, index=True)
    password_hash = db.Column(db.String(255))
    email = db.Column(db.String(100), unique=True, index=True)
    
    # Profile
    name = db.Column(db.String(100))
    avatar_url = db.Column(db.String(500))
    age = db.Column(db.Integer)
    
    # Medical
    disease = db.Column(db.Text)
    allergy = db.Column(db.Text)
    blood_group = db.Column(db.String(10))
    
    # Email Verification
    email_verified = db.Column(db.Boolean, default=False)
    email_verification_token = db.Column(db.String(255))
    
    # Password Reset
    password_reset_token = db.Column(db.String(255))
    
    # Session Management
    remember_token = db.Column(db.String(255))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    kits = db.relationship('Kit', backref='user', lazy=True, cascade='all, delete-orphan')
```

---

## Code Examples

### Using Auth Utils

```python
from auth_utils import AuthUtils

# 1. Hash a password
password = "UserPassword123"
hashed = AuthUtils.hash_password(password)
# Output: pbkdf2:sha256$...$...

# 2. Verify password
is_valid = AuthUtils.verify_password(hashed, "UserPassword123")
# Output: True

is_valid = AuthUtils.verify_password(hashed, "WrongPassword")
# Output: False

# 3. Validate password strength
is_strong, errors = AuthUtils.validate_password("weak")
# Output: (False, ["Password must be at least 8 characters long", ...])

is_strong, errors = AuthUtils.validate_password("StrongPass123")
# Output: (True, [])

# 4. Validate email
is_valid = AuthUtils.validate_email("john@example.com")
# Output: True

# 5. Validate and format phone
formatted = AuthUtils.validate_phone("98765 43210")
# Output: "+919876543210"

# 6. Validate username
is_valid, error = AuthUtils.validate_username("john_doe")
# Output: (True, "")

is_valid, error = AuthUtils.validate_username("ab")
# Output: (False, "Username must be at least 3 characters")

# 7. Generate token
token = AuthUtils.generate_token()
# Output: "random_secure_token_string..."

token_long = AuthUtils.generate_token(64)
# Output: Longer token
```

### Using Decorators

```python
from auth_utils import login_required, require_no_cache

@app.route('/protected')
@login_required
def protected_route():
    # Only accessible if user is logged in
    return "Welcome, " + session['username']

@app.route('/no-cache')
@require_no_cache
def no_cache_route():
    # Cannot be cached, prevents back-button access
    return "This won't be cached"

# Combine decorators
@app.route('/protected-no-cache')
@login_required
@require_no_cache
def protected_no_cache():
    return "Protected AND no-cache"
```

### Working with User Model

```python
from models import User, db
from datetime import datetime

# Create new user
user = User(
    phone="+919876543210",
    username="john_doe",
    email="john@example.com",
    name="John Doe",
    age=30,
    password_hash=AuthUtils.hash_password("password"),
    email_verified=False,
    email_verification_token=AuthUtils.generate_token()
)
db.session.add(user)
db.session.commit()

# Find user
user = User.query.filter_by(username="john_doe").first()
user = User.query.filter_by(email="john@example.com").first()
user = User.query.get(1)

# Update user
user.age = 31
user.blood_group = "O+"
user.last_login = datetime.utcnow()
db.session.commit()

# Delete user
db.session.delete(user)
db.session.commit()

# Query multiple users
users = User.query.filter(User.email_verified == False).all()
users = User.query.filter(User.age > 25).all()

# Convert to dictionary
user_dict = user.to_dict()
```

---

## Integration Guide

### Add Authentication to Existing Route

```python
from flask import session, redirect, url_for
from auth_utils import login_required

@app.route('/my-medicines')
@login_required
def view_medicines():
    user_id = session['user_id']
    user = User.query.get(user_id)
    return render_template('medicines.html', user=user)
```

### Protect an API Endpoint

```python
from routes.auth_routes import auth_bp

@auth_bp.route('/user-data', methods=['GET'])
@login_required
def get_user_data():
    user_id = session['user_id']
    user = User.query.get(user_id)
    return jsonify({"success": True, "user": user.to_dict()})
```

### Add Email Verification Email

```python
# In routes/auth_routes.py - register_v2 endpoint
# After creating user:

send_verification_email(user.email, user.email_verification_token, user.id)

def send_verification_email(email, token, user_id):
    """Send email verification link"""
    verification_url = url_for('auth.verify_email', token=token, user_id=user_id, _external=True)
    
    subject = "Email Verification - Medicine Kit"
    body = f"""
    Click the link below to verify your email:
    {verification_url}
    """
    
    # Send using your email service (Gmail, Sendgrid, etc.)
    send_email(email, subject, body)
```

### Add Password Reset Email

```python
def send_password_reset_email(email, token):
    """Send password reset link"""
    reset_url = url_for('auth.reset_password', token=token, _external=True)
    
    subject = "Password Reset - Medicine Kit"
    body = f"""
    Click the link below to reset your password:
    {reset_url}
    """
    
    send_email(email, subject, body)
```

---

## Troubleshooting

### Issue: Can't import auth_utils
**Solution:**
```python
# Check file location
import os
print(os.path.exists('auth_utils.py'))  # Should be True

# Check syntax
python -m py_compile auth_utils.py
```

### Issue: Password hashing not working
**Solution:**
```python
# Verify werkzeug is installed
pip install werkzeug --upgrade

# Test directly
from werkzeug.security import generate_password_hash, check_password_hash
hash = generate_password_hash("test")
result = check_password_hash(hash, "test")  # Should be True
```

### Issue: Avatar upload fails
**Solution:**
```bash
# Create upload directory with proper permissions
mkdir -p static/uploads/avatars
chmod 755 static/uploads/avatars

# Verify Flask app can write to it
touch static/uploads/avatars/test.txt
rm static/uploads/avatars/test.txt
```

### Issue: Database column not found
**Solution:**
```python
# Recreate database with new schema
# Option 1: Delete old database
import os
os.remove('medicine_kit.db')

# Option 2: Drop and recreate tables
from app import db, app
with app.app_context():
    db.drop_all()
    db.create_all()
```

### Issue: Remember me not working
**Solution:**
```python
# Check app configuration
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_REFRESH_EACH_REQUEST'] = True
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
```

---

## Performance Optimization

### Database Indexing
```python
# Already indexed in model:
- phone (UNIQUE)
- username (UNIQUE)
- email (UNIQUE)

# Consider adding for frequently searched fields:
# phone = db.Column(..., index=True)
```

### Password Hashing
```python
# Current: PBKDF2 (iterative, slower, secure)
# Alternative: If security is lower priority:
# werkzeug.security.generate_password_hash(password, method='pbkdf2:sha1')

# Note: PBKDF2 SHA-256 is current best practice
```

### File Upload Optimization
```python
# Resize images after upload for storage efficiency
from PIL import Image

img = Image.open(file_path)
img.thumbnail((500, 500))
img.save(file_path, 'JPEG', quality=85)
```

---

**Last Updated:** March 23, 2026
**Version:** 2.0.0
**Maintainer:** Development Team
