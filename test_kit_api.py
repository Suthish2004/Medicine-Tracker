"""Test Kit API"""
from app import app
import json

def test_api():
    with app.test_client() as client:
        # Test health
        res = client.get('/kit/health')
        print(f'Health Check: {res.status_code}')
        
        # Test get medicines
        res = client.get('/kit/medicines')
        data = res.get_json()
        print(f'Medicines: {len(data.get("medicines", []))}')
        
        # Test create kit
        kit_data = {
            'phone': '9876543210',
            'kit_name': 'My Monthly Medicines',
            'items': [
                {'medicine_name': 'Paracetamol', 'quantity': 10},
                {'medicine_name': 'Vitamin C', 'quantity': 5}
            ]
        }
        res = client.post('/kit/create', 
                          data=json.dumps(kit_data),
                          content_type='application/json')
        data = res.get_json()
        print(f'Create Kit: {res.status_code} - Success: {data.get("success")}')
        
        # Test get user kits
        res = client.get('/kit/user/9876543210')
        data = res.get_json()
        print(f'Get Kits: {res.status_code} - Count: {data.get("count")}')
        
        # Test generate order
        res = client.post('/kit/1/generate-order')
        data = res.get_json()
        print(f'Generate Order: {res.status_code}')
        if data.get('success'):
            print(f'  Medicines: {len(data.get("order_data", {}).get("medicines", []))}')

if __name__ == '__main__':
    test_api()
