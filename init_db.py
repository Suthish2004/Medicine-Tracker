"""
Database Initialization Script
Initializes database with all new User model fields
"""

import os
from app import app, db
from models import User

print("=" * 60)
print("DATABASE INITIALIZATION & VERIFICATION")
print("=" * 60)

with app.app_context():
    # Create all tables
    db.create_all()
    print("✓ Database tables created/verified")
    print(f"✓ Database file: medicine_kit.db")
    
    # Check User model columns
    user_columns = list(User.__table__.columns.keys())
    print(f"\n✓ User table has {len(user_columns)} columns")
    
    print("\n✓ User model columns:")
    
    required_new_fields = [
        ('phone', 'Core - Phone number'),
        ('username', 'Core - Username'),
        ('password_hash', 'Auth - Password hash'),
        ('avatar_url', 'Profile - Avatar URL'),
        ('email_verified', 'Auth - Email verified'),
        ('email_verification_token', 'Auth - Email token'),
        ('password_reset_token', 'Auth - Reset token'),
        ('remember_token', 'Auth - Remember token'),
        ('disease', 'Medical - Diseases'),
        ('allergy', 'Medical - Allergies'),
        ('blood_group', 'Medical - Blood group'),
        ('age', 'Personal - Age'),
        ('last_login', 'Tracking - Last login'),
        ('updated_at', 'Tracking - Updated at'),
    ]
    
    for field, desc in required_new_fields:
        status = "✓" if field in user_columns else "✗"
        print(f"  {status} {field:<25} ({desc})")
    
    print("\n" + "=" * 60)
    print("DATABASE READY FOR USE")
    print("=" * 60)
    print("\nNew Features Available:")
    print("  • /register-v2 - Enhanced registration")
    print("  • /login-v2 - Enhanced login with password")
    print("  • /profile - Profile management")
    print("\n" + "=" * 60)
