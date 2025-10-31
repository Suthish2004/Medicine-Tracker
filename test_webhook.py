"""
Simple test to verify your Flask app is receiving Twilio webhooks
Run this AFTER starting your Flask app with: python app.py
"""

import requests
from urllib.parse import urlencode

# Test data - simulating a WhatsApp message from Twilio
test_data = {
    'From': 'whatsapp:+918015251243',
    'To': 'whatsapp:+14155238886',
    'Body': 'ORD-001',
    'MessageSid': 'SMtest123456789',
    'AccountSid': 'ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',  # Test placeholder
    'NumMedia': '0'
}

print("=" * 60)
print("Testing Twilio WhatsApp Webhook")
print("=" * 60)
print()
print("Make sure your Flask app is running!")
print("Run in another window: python app.py")
print()

# Test local endpoint
local_url = "http://127.0.0.1:8000/whatsapp-order"

print(f"Testing endpoint: {local_url}")
print(f"Sending test message: {test_data['Body']}")
print()

try:
    response = requests.post(local_url, data=test_data)
    print("✅ SUCCESS! Flask app received the request")
    print(f"Response Status: {response.status_code}")
    print(f"Response Body:\n{response.text}")
    print()
    print("This means your webhook is working correctly!")
    print("If Twilio is configured properly, you should get a reply on WhatsApp.")
    
except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to Flask app")
    print("Make sure you've run: python app.py")
    print()
    print("Steps to fix:")
    print("1. Open PowerShell in your medicine tracker folder")
    print("2. Run: python app.py")
    print("3. Keep that window open")
    print("4. Then run this test again")
    
except Exception as e:
    print(f"❌ ERROR: {e}")

print()
print("=" * 60)
