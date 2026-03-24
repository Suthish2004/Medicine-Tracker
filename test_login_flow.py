#!/usr/bin/env python3
"""
Test script to verify login functionality for email, phone, and username
Tests the /api/auth/login-v2 endpoint
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api/auth"

def test_login_with_email():
    """Test login with email"""
    print("\n" + "="*60)
    print("TEST 1: Login with Email")
    print("="*60)
    
    payload = {
        "identifier": "test@example.com",
        "password": "TestPass123",
        "remember_me": False
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_login_with_phone():
    """Test login with phone number"""
    print("\n" + "="*60)
    print("TEST 2: Login with Phone Number")
    print("="*60)
    
    # Test with different phone formats
    phone_formats = [
        "+919876543210",
        "9876543210",
        "+91 98765 43210",
        "98765-43210"
    ]
    
    for phone in phone_formats:
        payload = {
            "identifier": phone,
            "password": "TestPass123",
            "remember_me": False
        }
        
        try:
            response = requests.post(
                f"{API_BASE}/login-v2",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            print(f"\nPhone Format: {phone}")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except Exception as e:
            print(f"Error with {phone}: {e}")

def test_login_with_username():
    """Test login with username"""
    print("\n" + "="*60)
    print("TEST 3: Login with Username")
    print("="*60)
    
    payload = {
        "identifier": "john_doe",
        "password": "TestPass123",
        "remember_me": False
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_remember_me():
    """Test login with remember me enabled"""
    print("\n" + "="*60)
    print("TEST 4: Login with Remember Me")
    print("="*60)
    
    payload = {
        "identifier": "test@example.com",
        "password": "TestPass123",
        "remember_me": True
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_invalid_credentials():
    """Test login with invalid credentials"""
    print("\n" + "="*60)
    print("TEST 5: Invalid Credentials")
    print("="*60)
    
    payload = {
        "identifier": "invalid@example.com",
        "password": "WrongPassword123"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 401
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_missing_fields():
    """Test login with missing fields"""
    print("\n" + "="*60)
    print("TEST 6: Missing Required Fields")
    print("="*60)
    
    # Missing password
    payload = {"identifier": "test@example.com"}
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        print(f"Missing password - Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("\n" + "🔐 LOGIN FUNCTIONALITY TEST SUITE".center(60))
    print("=" * 60)
    print(f"Base URL: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Run tests
        test_login_with_email()
        test_login_with_phone()
        test_login_with_username()
        test_remember_me()
        test_invalid_credentials()
        test_missing_fields()
        
        print("\n" + "="*60)
        print("✓ All tests completed!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test suite error: {e}\n")
