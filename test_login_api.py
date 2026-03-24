#!/usr/bin/env python3
"""
API Login Testing Script
Tests all three login methods with actual HTTP requests
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"
API_BASE = f"{BASE_URL}/api/auth"

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_test(test_num, description):
    print(f"\n📝 TEST {test_num}: {description}")
    print("-" * 70)

def print_result(success, message):
    symbol = "✓" if success else "✗"
    print(f"{symbol} {message}")

def test_login_api(identifier, password, test_num, test_name):
    """Test login with given credentials"""
    print_test(test_num, test_name)
    
    payload = {
        "identifier": identifier,
        "password": password,
        "remember_me": False
    }
    
    print(f"Request to: POST {API_BASE}/login-v2")
    print(f"Payload:")
    print(f"  - identifier: {identifier}")
    print(f"  - password: {'*' * len(password)}")
    print(f"  - remember_me: false")
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        data = response.json()
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response:")
        print(json.dumps(data, indent=2))
        
        if response.status_code == 200:
            print_result(True, "Login successful! ✅")
            return True
        else:
            message = data.get('message', 'Unknown error')
            print_result(False, f"Login failed: {message}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_result(False, "Could not connect to server. Is Flask running?")
        return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

def test_invalid_login():
    """Test with invalid credentials"""
    print_test("X", "Invalid Credentials (Should Fail)")
    
    payload = {
        "identifier": "invalid@example.com",
        "password": "WrongPassword123"
    }
    
    print(f"Request to: POST {API_BASE}/login-v2")
    print(f"Testing with: invalid@example.com / WrongPassword123")
    
    try:
        response = requests.post(
            f"{API_BASE}/login-v2",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        data = response.json()
        print(f"\nResponse Status: {response.status_code}")
        print(json.dumps(data, indent=2))
        
        if response.status_code == 401:
            print_result(True, "Correctly rejected invalid credentials ✅")
            return True
        else:
            print_result(False, f"Unexpected status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

def main():
    print("\n" + "🔐 API LOGIN ENDPOINT TESTING".center(70))
    print("="*70)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"API Base URL: {API_BASE}")
    
    results = []
    
    # Test 1: Email Login
    results.append(test_login_api(
        "test@example.com",
        "TestPass123",
        1,
        "Email Login (test@example.com)"
    ))
    
    # Test 2: Phone Login
    results.append(test_login_api(
        "+919876543210",
        "TestPass123",
        2,
        "Phone Login (+919876543210)"
    ))
    
    # Test 3: Phone Login with spaces
    results.append(test_login_api(
        "+91 98765 43210",
        "TestPass123",
        3,
        "Phone Login with Spaces (+91 98765 43210)"
    ))
    
    # Test 4: Username Login
    results.append(test_login_api(
        "testuser123",
        "TestPass123",
        4,
        "Username Login (testuser123)"
    ))
    
    # Test 5: Invalid Credentials
    results.append(test_invalid_login())
    
    # Summary
    print_header("TEST SUMMARY")
    passed = sum(results)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"\n  Passed: {passed}/{total} tests")
    print(f"  Pass Rate: {percentage:.1f}%")
    
    if passed == total:
        print("\n  🎉 ALL TESTS PASSED! Login system is working perfectly!")
        print("\n  You can now:")
        print("    • Access the login page at: http://127.0.0.1:8000/login-v2")
        print("    • Login with email, phone, or username")
        print("    • Test the 'Remember me' functionality")
        print("    • Create new user accounts via registration")
    else:
        print(f"\n  ⚠️  {total - passed} test(s) failed. See details above.")
    
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main()
