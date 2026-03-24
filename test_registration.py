"""
Test the simplified registration endpoint
"""
import requests
import json

API_BASE = 'http://localhost:5000/api/auth'

def test_registration():
    """Test the registration endpoint"""
    
    print("=" * 60)
    print("Testing Simplified Registration Form")
    print("=" * 60)
    
    # Test Case 1: Valid registration with all fields
    print("\n✓ Test 1: Valid registration with username, phone, email, password")
    payload = {
        "username": "testuser123",
        "phone": "+919876543210",
        "email": "test@example.com",
        "password": "SecurePass123"
    }
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(f'{API_BASE}/register-v2', json=payload)
        result = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print("✅ PASS - User registered successfully")
            user_id = result.get('user', {}).get('id')
        else:
            print(f"❌ FAIL - {result.get('message')}")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    # Test Case 2: Registration without email (optional)
    print("\n✓ Test 2: Registration without email (email is optional)")
    payload2 = {
        "username": "testuser456",
        "phone": "+919876543211",
        "password": "TestPass456"
    }
    print(f"Payload: {json.dumps(payload2, indent=2)}")
    
    try:
        response = requests.post(f'{API_BASE}/register-v2', json=payload2)
        result = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print("✅ PASS - User registered without email")
        else:
            print(f"❌ FAIL - {result.get('message')}")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    # Test Case 3: Duplicate username
    print("\n✓ Test 3: Duplicate username (should fail)")
    payload3 = {
        "username": "testuser123",  # Same as Test 1
        "phone": "+919876543212",
        "email": "different@example.com",
        "password": "AnotherPass123"
    }
    print(f"Payload: {json.dumps(payload3, indent=2)}")
    
    try:
        response = requests.post(f'{API_BASE}/register-v2', json=payload3)
        result = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if not result.get('success') and 'Username' in result.get('message', ''):
            print("✅ PASS - Correctly rejected duplicate username")
        else:
            print(f"❌ FAIL - Should reject duplicate username")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    # Test Case 4: Duplicate phone
    print("\n✓ Test 4: Duplicate phone number (should fail)")
    payload4 = {
        "username": "uniqueuser123",
        "phone": "+919876543210",  # Same as Test 1
        "email": "unique@example.com",
        "password": "UniquePass123"
    }
    print(f"Payload: {json.dumps(payload4, indent=2)}")
    
    try:
        response = requests.post(f'{API_BASE}/register-v2', json=payload4)
        result = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if not result.get('success') and 'Phone' in result.get('message', ''):
            print("✅ PASS - Correctly rejected duplicate phone")
        else:
            print(f"❌ FAIL - Should reject duplicate phone")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    # Test Case 5: Missing required field (no username)
    print("\n✓ Test 5: Missing username (should fail)")
    payload5 = {
        "phone": "+919876543213",
        "email": "nouser@example.com",
        "password": "NoUserPass123"
    }
    print(f"Payload: {json.dumps(payload5, indent=2)}")
    
    try:
        response = requests.post(f'{API_BASE}/register-v2', json=payload5)
        result = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if not result.get('success'):
            print("✅ PASS - Correctly rejected missing username")
        else:
            print(f"❌ FAIL - Should reject missing required fields")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    # Test Case 6: Weak password
    print("\n✓ Test 6: Weak password (should fail)")
    payload6 = {
        "username": "weakpass",
        "phone": "+919876543214",
        "email": "weak@example.com",
        "password": "weak"  # Too simple
    }
    print(f"Payload: {json.dumps(payload6, indent=2)}")
    
    try:
        response = requests.post(f'{API_BASE}/register-v2', json=payload6)
        result = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if not result.get('success') and 'Password' in result.get('message', ''):
            print("✅ PASS - Correctly rejected weak password")
        else:
            print(f"❌ FAIL - Should reject weak password")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Testing Complete!")
    print("=" * 60)

if __name__ == '__main__':
    test_registration()
