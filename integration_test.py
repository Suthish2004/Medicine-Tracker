"""
Comprehensive Integration Test
Verifies all new features are properly integrated and working
"""

import os
import sys
from app import app, db
from models import User
from auth_utils import AuthUtils

print("\n" + "=" * 80)
print("COMPREHENSIVE INTEGRATION TEST")
print("=" * 80)

test_results = []

def test(name, condition, details=""):
    """Record test result"""
    status = "✓ PASS" if condition else "✗ FAIL"
    test_results.append((name, condition, details))
    print(f"\n{status}: {name}")
    if details:
        print(f"     {details}")
    return condition

# 1. Module Imports
print("\n" + "-" * 80)
print("1. MODULE IMPORTS")
print("-" * 80)

try:
    from auth_utils import AuthUtils
    test("auth_utils module", True, "Successfully imported")
except Exception as e:
    test("auth_utils module", False, str(e))

try:
    from routes.auth_routes import auth_bp
    test("auth_routes blueprint", True, "Successfully imported")
except Exception as e:
    test("auth_routes blueprint", False, str(e))

try:
    from routes.profile_routes import profile_bp
    test("profile_routes blueprint", True, "Successfully imported")
except Exception as e:
    test("profile_routes blueprint", False, str(e))

# 2. Database Schema
print("\n" + "-" * 80)
print("2. DATABASE SCHEMA")
print("-" * 80)

with app.app_context():
    db.create_all()
    user_columns = {col.name for col in User.__table__.columns}
    
    required_fields = [
        'username', 'password_hash', 'avatar_url',
        'email_verified', 'email_verification_token',
        'password_reset_token', 'remember_token',
        'disease', 'allergy', 'blood_group', 'age',
        'last_login', 'updated_at'
    ]
    
    for field in required_fields:
        test(f"Database field: {field}", field in user_columns, 
             "Column exists in User table")

# 3. Password Hashing
print("\n" + "-" * 80)
print("3. PASSWORD SECURITY")
print("-" * 80)

try:
    password = "TestPass123"
    hashed = AuthUtils.hash_password(password)
    verified = AuthUtils.verify_password(hashed, password)
    test("Password hashing", hashed != password and verified, 
         f"Hash created and verified: {hashed[:30]}...")
except Exception as e:
    test("Password hashing", False, str(e))

try:
    is_valid, errors = AuthUtils.validate_password("weak")
    test("Weak password detection", not is_valid, 
         f"Detected: {', '.join(errors[:2])}")
except Exception as e:
    test("Weak password detection", False, str(e))

try:
    is_valid, errors = AuthUtils.validate_password("StrongPass123")
    test("Strong password acceptance", is_valid, 
         "StrongPass123 meets all requirements")
except Exception as e:
    test("Strong password acceptance", False, str(e))

# 4. Validation Functions
print("\n" + "-" * 80)
print("4. VALIDATION FUNCTIONS")
print("-" * 80)

try:
    email_valid = AuthUtils.validate_email("test@example.com")
    test("Email validation", email_valid, "Valid email accepted")
except Exception as e:
    test("Email validation", False, str(e))

try:
    phone_formatted = AuthUtils.validate_phone("9876543210")
    test("Phone formatting", phone_formatted and phone_formatted.startswith("+91"), 
         f"Phone formatted to: {phone_formatted}")
except Exception as e:
    test("Phone formatting", False, str(e))

try:
    username_valid, error = AuthUtils.validate_username("john_doe")
    test("Username validation", username_valid, 
         "Valid username: john_doe")
except Exception as e:
    test("Username validation", False, str(e))

# 5. Token Generation
print("\n" + "-" * 80)
print("5. TOKEN GENERATION")
print("-" * 80)

try:
    token = AuthUtils.generate_token()
    test("Random token generation", len(token) > 20, 
         f"Generated 32-byte token: {token[:20]}...")
except Exception as e:
    test("Random token generation", False, str(e))

# 6. Flask Routes
print("\n" + "-" * 80)
print("6. FLASK ROUTES REGISTRATION")
print("-" * 80)

required_routes = [
    '/register-v2',
    '/login-v2',
    '/profile',
    '/api/auth/register-v2',
    '/api/auth/login-v2',
    '/api/auth/login-phone',
    '/api/profile/me',
]

all_routes = [rule.rule for rule in app.url_map.iter_rules()]

for route in required_routes:
    test(f"Route: {route}", route in all_routes, 
         f"Registered: {route}")

# 7. Configuration
print("\n" + "-" * 80)
print("7. APP CONFIGURATION")
print("-" * 80)

test("Session lifetime", app.config.get('PERMANENT_SESSION_LIFETIME'), 
     f"Configured: {app.config.get('PERMANENT_SESSION_LIFETIME')}")

test("Session HTTP only", app.config.get('SESSION_COOKIE_HTTPONLY'), 
     "Session cookies are HTTP only")

test("Session SameSite", app.config.get('SESSION_COOKIE_SAMESITE') == 'Lax', 
     f"SameSite policy: {app.config.get('SESSION_COOKIE_SAMESITE')}")

# 8. File Directories
print("\n" + "-" * 80)
print("8. FILE DIRECTORIES")
print("-" * 80)

dirs_to_check = [
    ('static/uploads/avatars', 'Avatar upload directory'),
    ('routes', 'Routes directory'),
    ('templates/user', 'User templates directory'),
]

for dir_path, description in dirs_to_check:
    exists = os.path.isdir(dir_path)
    test(description, exists, f"Path: {dir_path}")

# 9. Template Files
print("\n" + "-" * 80)
print("9. TEMPLATE FILES")
print("-" * 80)

templates_to_check = [
    ('templates/user/login-v2.html', 'Enhanced login template'),
    ('templates/user/register-v2.html', 'Enhanced registration template'),
    ('templates/user/profile-edit.html', 'Profile management template'),
]

for template_path, description in templates_to_check:
    exists = os.path.isfile(template_path)
    test(description, exists, f"Path: {template_path}")

# Summary
print("\n" + "=" * 80)
print("TEST SUMMARY")
print("=" * 80)

passed = sum(1 for _, result, _ in test_results if result)
total = len(test_results)
percentage = (passed / total * 100) if total > 0 else 0

print(f"\nTotal Tests: {total}")
print(f"Passed:      {passed}")
print(f"Failed:      {total - passed}")
print(f"Success:     {percentage:.1f}%")

if passed == total:
    print("\n✓ ALL TESTS PASSED - APPLICATION IS READY!")
    sys.exit(0)
else:
    print("\n✗ SOME TESTS FAILED - REVIEW ABOVE")
    sys.exit(1)
