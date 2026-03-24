#!/usr/bin/env python3
"""
Quick login verification script
Creates a test user and verifies email/phone/username login works
"""

import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User
from auth_utils import AuthUtils
from datetime import datetime

def create_test_user():
    """Create a test user for login testing"""
    print("\n" + "="*70)
    print("CREATING TEST USER FOR LOGIN VERIFICATION")
    print("="*70)
    
    with app.app_context():
        # Check if test user already exists
        existing = User.query.filter_by(phone="+919876543210").first()
        if existing:
            print("✓ Test user already exists")
            print(f"  ID: {existing.id}")
            print(f"  Phone: {existing.phone}")
            print(f"  Email: {existing.email}")
            print(f"  Username: {existing.username}")
            return existing
        
        # Create new test user
        test_user = User(
            phone="+919876543210",
            email="test@medicinekit.com",
            username="testuser123",
            name="Test User",
            password_hash=AuthUtils.hash_password("TestPass123"),
            email_verified=True,
            created_at=datetime.utcnow()
        )
        
        try:
            db.session.add(test_user)
            db.session.commit()
            
            print("\n✓ Test user created successfully!")
            print(f"\nTest User Credentials:")
            print(f"  Phone:    {test_user.phone}")
            print(f"  Email:    {test_user.email}")
            print(f"  Username: {test_user.username}")
            print(f"  Password: TestPass123")
            print(f"\nYou can login with any of these identifiers:")
            print(f"  1. Email:    test@medicinekit.com + TestPass123")
            print(f"  2. Phone:    +919876543210 + TestPass123")
            print(f"  3. Username: testuser123 + TestPass123")
            
            return test_user
        except Exception as e:
            print(f"\n✗ Error creating test user: {e}")
            db.session.rollback()
            return None

def verify_password():
    """Verify password hashing and verification works"""
    print("\n" + "="*70)
    print("VERIFYING PASSWORD HASHING")
    print("="*70)
    
    test_password = "TestPass123"
    
    # Hash the password
    hashed = AuthUtils.hash_password(test_password)
    print(f"\n✓ Password hashed")
    print(f"  Original: {test_password}")
    print(f"  Hash:     {hashed[:50]}...")
    
    # Verify password
    is_valid = AuthUtils.verify_password(hashed, test_password)
    print(f"\n✓ Password verification: {'PASS' if is_valid else 'FAIL'}")
    
    # Test wrong password
    is_wrong = AuthUtils.verify_password(hashed, "WrongPassword123")
    print(f"✓ Wrong password rejected: {'PASS' if not is_wrong else 'FAIL'}")
    
    return is_valid and not is_wrong

def main():
    print("\n" + "🔐 LOGIN VERIFICATION SUITE".center(70))
    print("="*70)
    
    # Step 1: Verify password functions
    if not verify_password():
        print("\n✗ Password verification failed!")
        return False
    
    # Step 2: Create test user
    user = create_test_user()
    if not user:
        print("\n✗ Failed to create test user!")
        return False
    
    # Step 3: Instructions
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("""
1. Open your browser and go to: http://127.0.0.1:8000/login-v2

2. Try logging in with these test credentials:

   ✓ Try Email Login:
     - Enter: test@medicinekit.com
     - Password: TestPass123
     - Click Login

   ✓ Try Phone Login:
     - Enter: +919876543210
     - Password: TestPass123
     - Click Login

   ✓ Try Username Login:
     - Enter: testuser123
     - Password: TestPass123
     - Click Login

3. All three methods should successfully log you in! ✓

4. If you see error messages, check the Flask console output for details.
""")
    
    print("="*70)
    print("✓ Setup complete! Ready for login testing")
    print("="*70 + "\n")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
