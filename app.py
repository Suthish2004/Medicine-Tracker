import os
import re
import json
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from flask_cors import CORS
from dotenv import load_dotenv
from uuid import uuid4
from apscheduler.schedulers.background import BackgroundScheduler

# Import blueprints from routes
from routes.health_routes import health_bp, medicine_bp, maps_bp

app = Flask(__name__, template_folder='templates')
CORS(app)
load_dotenv()

# Register blueprints
app.register_blueprint(health_bp)
app.register_blueprint(medicine_bp)
app.register_blueprint(maps_bp)

# --- TWILIO CREDENTIALS ---
ACCOUNT_SID = os.getenv("ACCOUNT_SID")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")
TWILIO_WHATSAPP_SANDBOX_NUMBER = "whatsapp:+14155238886"

client = Client(ACCOUNT_SID, AUTH_TOKEN) if all([ACCOUNT_SID, AUTH_TOKEN]) else None

if not client:
    print("!!! ERROR: Twilio ACCOUNT_SID or AUTH_TOKEN not found in .env file.")

# --- JSON FILE PATHS ---
ORDERS_FILE = "medicine_orders.json"
LOGIN_FILE = "login_data.json"
KITS_FILE = "medicine_kits.json"
SCHEDULES_FILE = "medicine_schedules.json"
AVAILABILITY_FILE = "medicine_availability.json"

# =====================================================================
# --- HELPER FUNCTIONS FOR JSON FILE OPERATIONS ---
# =====================================================================

def load_json_file(filepath):
    """Load data from JSON file"""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
    return {}

def save_json_file(filepath, data):
    """Save data to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving {filepath}: {e}")
        return False

def load_orders_from_file():
    data = load_json_file(ORDERS_FILE)
    return data.get('users', {})

def get_order_details(order_number):
    try:
        users = load_orders_from_file()
        for user_id, user_data in users.items():
            for order in user_data.get('orders', []):
                if order.get('orderNumber', '').upper() == order_number.upper():
                    return {
                        "orderNumber": order.get('orderNumber'),
                        "status": order.get('status'),
                        "patientName": order.get('patientName'),
                        "orderDate": order.get('orderDate'),
                        "deliveryDate": order.get('deliveryDate'),
                        "medicines": order.get('medicines', [])
                    }
    except Exception as e:
        print(f"Error getting order details: {e}")
    return None

# =====================================================================
# --- FRONT-END WEBSITE ROUTES ---
# =====================================================================

@app.route('/')
def serve_index():
    return render_template("user/1st.html")

@app.route('/login')
def serve_login():
    return render_template("user/login.html")

@app.route('/category')
def serve_category():
    return render_template("user/category.html")

@app.route('/shop')
def serve_shop():
    return render_template("user/shop.html")

@app.route('/medicine')
def serve_medicine():
    return render_template("user/medicine.html")

@app.route('/kit')
def serve_kit():
    return render_template("user/default.html")

@app.route('/order')
def serve_order():
    return render_template("user/order.html")

@app.route('/order-success')
def serve_order_success():
    return render_template("user/order-success.html")

@app.route('/siddha')
def serve_siddha():
    return render_template("user/siddha.html")

@app.route('/diet')
def serve_diet():
    return render_template("user/diet.html")

@app.route('/prescription')
def serve_prescription():
    return render_template("user/prescription.html")

@app.route('/prescription-scanner')
def serve_prescription_scanner():
    return render_template("user/prescription_scanner.html")

@app.route('/prescription-clean')
def serve_prescription_clean():
    return render_template("user/prescription_clean.html")

# =====================================================================
# --- LOGIN API ---
# =====================================================================

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle user login and store in JSON"""
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        phone = data.get('phone')
        age = data.get('age')
        
        if not all([username, email, phone, age]):
            return jsonify({"success": False, "message": "Missing required fields"}), 400
        
        # Load existing login data
        login_data = load_json_file(LOGIN_FILE)
        if 'users' not in login_data:
            login_data = {"users": [], "nextId": 1}
        
        # Check if user already exists (by email)
        existing_user = None
        for user in login_data['users']:
            if user.get('email') == email:
                existing_user = user
                break
        
        if existing_user:
            # Update existing user
            existing_user['username'] = username
            existing_user['phone'] = phone
            existing_user['age'] = age
            existing_user['loginTime'] = datetime.utcnow().isoformat() + 'Z'
            existing_user['timestamp'] = int(datetime.utcnow().timestamp() * 1000)
            user_id = existing_user['id']
            is_new = False
        else:
            # Create new user
            user_id = login_data.get('nextId', 1)
            new_user = {
                "id": user_id,
                "username": username,
                "email": email,
                "phone": phone,
                "age": int(age),
                "loginTime": datetime.utcnow().isoformat() + 'Z',
                "timestamp": int(datetime.utcnow().timestamp() * 1000)
            }
            login_data['users'].append(new_user)
            login_data['nextId'] = user_id + 1
            is_new = True
        
        # Save to file
        if save_json_file(LOGIN_FILE, login_data):
            return jsonify({
                "success": True,
                "userId": user_id,
                "user": {
                    "id": user_id,
                    "username": username,
                    "email": email,
                    "phone": phone,
                    "age": age
                },
                "isNewUser": is_new
            })
        else:
            return jsonify({"success": False, "message": "Failed to save login data"}), 500
            
    except Exception as e:
        print(f"Error in login API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- USER PROFILE API ---
# =====================================================================

@app.route('/api/user-profile/<user_id>', methods=['GET', 'POST'])
def api_user_profile(user_id):
    """Get or update user profile"""
    try:
        login_data = load_json_file(LOGIN_FILE)
        
        if request.method == 'GET':
            # Get user profile
            for user in login_data.get('users', []):
                if str(user.get('id')) == str(user_id):
                    profile = user.get('profile', {})
                    return jsonify({"success": True, "profile": profile})
            return jsonify({"success": False, "message": "User not found"}), 404
        
        elif request.method == 'POST':
            # Update user profile
            data = request.get_json()
            for user in login_data.get('users', []):
                if str(user.get('id')) == str(user_id):
                    user['profile'] = {
                        "name": data.get('name', ''),
                        "disease": data.get('disease', ''),
                        "allergy": data.get('allergy', ''),
                        "blood_group": data.get('blood_group', '')
                    }
                    if save_json_file(LOGIN_FILE, login_data):
                        return jsonify({"success": True, "profile": user['profile']})
                    else:
                        return jsonify({"success": False, "message": "Failed to save profile"}), 500
            return jsonify({"success": False, "message": "User not found"}), 404
            
    except Exception as e:
        print(f"Error in user profile API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- MEDICINE KITS API ---
# =====================================================================

@app.route('/api/medicine-kits', methods=['GET', 'POST'])
def api_medicine_kits():
    """Get or create medicine kits"""
    try:
        if request.method == 'GET':
            user_id = request.args.get('userId', '1')
            kits_data = load_json_file(KITS_FILE)
            user_kits = kits_data.get('users', {}).get(str(user_id), {})
            return jsonify({
                "success": True,
                "kits": user_kits.get('kits', []),
                "userId": user_id
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            user_id = str(data.get('userId', '1'))
            
            kits_data = load_json_file(KITS_FILE)
            if 'users' not in kits_data:
                kits_data = {"users": {}}
            
            if user_id not in kits_data['users']:
                kits_data['users'][user_id] = {
                    "userId": user_id,
                    "username": data.get('username', f'User {user_id}'),
                    "kits": [],
                    "nextKitId": 1
                }
            
            user_data = kits_data['users'][user_id]
            kit_id = user_data.get('nextKitId', 1)
            
            new_kit = {
                "id": kit_id,
                "kitType": data.get('kitType', 'custom'),
                "kitName": data.get('kitName', 'Custom Kit'),
                "quantity": data.get('quantity', 1),
                "details": data.get('details', ''),
                "status": "requested",
                "requestDate": data.get('requestDate', datetime.now().strftime('%Y-%m-%d')),
                "deliveryDate": data.get('deliveryDate', (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')),
                "notes": data.get('notes', ''),
                "createdAt": datetime.utcnow().isoformat() + 'Z'
            }
            
            user_data['kits'].append(new_kit)
            user_data['nextKitId'] = kit_id + 1
            
            if save_json_file(KITS_FILE, kits_data):
                return jsonify({"success": True, "kit": new_kit, "userId": user_id})
            else:
                return jsonify({"success": False, "message": "Failed to save kit"}), 500
                
    except Exception as e:
        print(f"Error in medicine kits API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- MEDICINE SCHEDULES API ---
# =====================================================================

@app.route('/api/medicine-schedules', methods=['GET', 'POST'])
def api_medicine_schedules():
    """Get or create medicine schedules"""
    try:
        if request.method == 'GET':
            user_id = request.args.get('userId', '1')
            schedules_data = load_json_file(SCHEDULES_FILE)
            user_schedules = schedules_data.get('users', {}).get(str(user_id), {})
            
            # Return schedule data with common medicines and frequency options
            return jsonify({
                "success": True,
                "schedules": user_schedules.get('schedules', []),
                "userId": user_id,
                "commonMedicines": ["Paracetamol", "Ibuprofen", "Amoxicillin", "Cetirizine", "Omeprazole"],
                "frequencyOptions": ["Daily", "Weekly", "Monthly", "Yearly"]
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            user_id = str(data.get('userId', '1'))
            
            schedules_data = load_json_file(SCHEDULES_FILE)
            if 'users' not in schedules_data:
                schedules_data = {"users": {}}
            
            if user_id not in schedules_data['users']:
                schedules_data['users'][user_id] = {
                    "userId": user_id,
                    "schedules": [],
                    "nextScheduleId": 1
                }
            
            user_data = schedules_data['users'][user_id]
            schedule_id = user_data.get('nextScheduleId', 1)
            
            new_schedule = {
                "id": schedule_id,
                "patientName": data.get('patientName', ''),
                "medicine": data.get('medicine', ''),
                "deliveryDate": data.get('deliveryDate', ''),
                "frequency": data.get('frequency', 'Daily'),
                "duration": data.get('duration', 30),
                "notes": data.get('notes', ''),
                "createdAt": datetime.utcnow().isoformat() + 'Z'
            }
            
            user_data['schedules'].append(new_schedule)
            user_data['nextScheduleId'] = schedule_id + 1
            
            if save_json_file(SCHEDULES_FILE, schedules_data):
                return jsonify({"success": True, "schedule": new_schedule, "userId": user_id})
            else:
                return jsonify({"success": False, "message": "Failed to save schedule"}), 500
                
    except Exception as e:
        print(f"Error in medicine schedules API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- MEDICINE ORDERS API ---
# =====================================================================

@app.route('/api/medicine-orders', methods=['GET', 'POST'])
def api_medicine_orders():
    """Get or create medicine orders"""
    try:
        if request.method == 'GET':
            user_id = request.args.get('userId', '1')
            orders_data = load_json_file(ORDERS_FILE)
            user_orders = orders_data.get('users', {}).get(str(user_id), {})
            return jsonify({
                "success": True,
                "orders": user_orders.get('orders', []),
                "userId": user_id
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            user_id = str(data.get('userId', '1'))
            
            orders_data = load_json_file(ORDERS_FILE)
            if 'users' not in orders_data:
                orders_data = {"users": {}}
            
            if user_id not in orders_data['users']:
                orders_data['users'][user_id] = {
                    "userId": user_id,
                    "orders": [],
                    "nextOrderNumber": 1
                }
            
            user_data = orders_data['users'][user_id]
            order_num = user_data.get('nextOrderNumber', 1)
            order_number = f"ORD-{order_num:03d}"
            
            new_order = {
                "orderNumber": order_number,
                "patientName": data.get('patientName', ''),
                "medicines": data.get('medicines', []),
                "orderDate": data.get('orderDate', datetime.now().strftime('%Y-%m-%d')),
                "deliveryDate": data.get('deliveryDate', (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')),
                "deliveryAddress": data.get('deliveryAddress', ''),
                "phoneNumber": data.get('phoneNumber', ''),
                "status": "Pending",
                "notes": data.get('notes', ''),
                "createdAt": datetime.utcnow().isoformat() + 'Z'
            }
            
            user_data['orders'].append(new_order)
            user_data['nextOrderNumber'] = order_num + 1
            
            if save_json_file(ORDERS_FILE, orders_data):
                # Send WhatsApp confirmation if Twilio is configured
                if client and data.get('phoneNumber'):
                    try:
                        phone = data.get('phoneNumber')
                        if not phone.startswith('whatsapp:'):
                            phone = f"whatsapp:{phone}"
                        
                        message = f"✅ Your order placed successfully!\nOrder Number: {order_number}\nStatus: Pending\nDelivery Date: {new_order['deliveryDate']}"
                        
                        client.messages.create(
                            body=message,
                            from_=TWILIO_WHATSAPP_SANDBOX_NUMBER,
                            to=phone
                        )
                    except Exception as e:
                        print(f"WhatsApp notification failed: {e}")
                
                return jsonify({"success": True, "order": new_order, "userId": user_id})
            else:
                return jsonify({"success": False, "message": "Failed to save order"}), 500
                
    except Exception as e:
        print(f"Error in medicine orders API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- MEDICINE AVAILABILITY API ---
# =====================================================================

@app.route('/api/check-availability', methods=['POST'])
def api_check_availability():
    """Check medicine availability"""
    try:
        data = request.get_json()
        medicine = data.get('medicine', '').lower()
        location = data.get('location', '').lower()
        
        availability_data = load_json_file(AVAILABILITY_FILE)
        cities = availability_data.get('cities', [])
        
        # Find city
        city_info = None
        for city in cities:
            if city.get('name', '').lower() == location or location in city.get('name', '').lower():
                city_info = city
                break
        
        if not city_info:
            return jsonify({
                "available": False,
                "message": f"Location '{location}' not found in our database",
                "city": None
            })
        
        # Check medicine availability in city
        medicines = city_info.get('medicines', [])
        medicine_found = None
        for med in medicines:
            if medicine in med.get('name', '').lower():
                medicine_found = med
                break
        
        if medicine_found and medicine_found.get('available', False):
            return jsonify({
                "available": True,
                "message": f"✅ {medicine_found.get('name')} is available in {city_info.get('name')}",
                "city": {
                    "name": city_info.get('name'),
                    "state": city_info.get('state')
                },
                "delivery_time": medicine_found.get('delivery_time', '2-3 days'),
                "pharmacy_count": medicine_found.get('pharmacy_count', 3)
            })
        else:
            return jsonify({
                "available": False,
                "message": f"❌ {medicine} is currently out of stock in {city_info.get('name')}",
                "city": {
                    "name": city_info.get('name'),
                    "state": city_info.get('state')
                },
                "reason": "Out of stock"
            })
            
    except Exception as e:
        print(f"Error in check availability API: {e}")
        return jsonify({"available": False, "message": str(e)}), 500

@app.route('/api/medicines', methods=['GET'])
def api_medicines_list():
    """Get list of all available medicines"""
    try:
        availability_data = load_json_file(AVAILABILITY_FILE)
        all_medicines = []
        
        for city in availability_data.get('cities', []):
            for med in city.get('medicines', []):
                if med.get('name') not in [m.get('name') for m in all_medicines]:
                    all_medicines.append({"name": med.get('name')})
        
        return jsonify(all_medicines)
    except Exception as e:
        print(f"Error in medicines list API: {e}")
        return jsonify([])

@app.route('/api/cities', methods=['GET'])
def api_cities_list():
    """Get list of all cities"""
    try:
        availability_data = load_json_file(AVAILABILITY_FILE)
        cities = availability_data.get('cities', [])
        return jsonify([{"name": c.get('name'), "state": c.get('state')} for c in cities])
    except Exception as e:
        print(f"Error in cities list API: {e}")
        return jsonify([])

# =====================================================================
# --- TWILIO WHATSAPP WEBHOOK ---
# =====================================================================

@app.route("/whatsapp-order", methods=['POST'])
def whatsapp_order():
    message_body = request.form.get('Body', '').strip()
    from_number_raw = request.form.get('From')
    response = MessagingResponse()
    reply_message_text = ""

    print(f"Incoming message from: {from_number_raw}, Body: {message_body}")

    order_match = re.search(r'(ORD-\d+)', message_body, re.IGNORECASE)
    if order_match:
        order_number = order_match.group(1)
        details = get_order_details(order_number)
        if details:
            reply_message_text = f"✅ Your order placed successfully!\nOrder Number: {details['orderNumber']}\nStatus: {details['status']}"
        else:
            reply_message_text = f"Sorry, could not find order: {order_number}. Please check the order number and try again."

    elif message_body.lower().startswith("status"):
        match = re.search(r'status\s+(ORD-\d+)', message_body, re.IGNORECASE)
        if match:
            order_number = match.group(1)
            details = get_order_details(order_number)
            if details:
                medicines_list = ", ".join([m.get('name', 'Unknown') for m in details.get('medicines', [])])
                reply_message_text = (
                    f"📋 Order Status\n"
                    f"Order: {details['orderNumber']}\n"
                    f"Status: {details['status']}\n"
                    f"Patient: {details['patientName']}\n"
                    f"Delivery Date: {details['deliveryDate']}\n"
                    f"Medicines: {medicines_list if medicines_list else 'N/A'}"
                )
            else:
                reply_message_text = f"Sorry, could not find order: {order_number}."
        else:
            reply_message_text = "To check status, send 'status ORD-XXX' (e.g., status ORD-001)."
    else:
        reply_message_text = "Welcome to Medicine Tracker!\nSend an order number (e.g., ORD-001) to confirm your order.\nOr send 'status ORD-XXX' to check order status."

    response.message(reply_message_text)
    return str(response)

# =====================================================================
# --- SCHEDULED MESSAGES ---
# =====================================================================

scheduler = BackgroundScheduler()

def send_scheduled_whatsapp(order_number, phone_number, message_text):
    if not client:
        return False
    try:
        whatsapp_number = f"whatsapp:{phone_number}"
        client.messages.create(
            body=message_text,
            from_=TWILIO_WHATSAPP_SANDBOX_NUMBER,
            to=whatsapp_number
        )
        return True
    except Exception:
        return False

@app.route("/schedule-message", methods=['POST'])
def schedule_message():
    if not client:
        return jsonify({"status": "error", "message": "Twilio client not configured"}), 500

    order_number = request.form.get('order_number')
    phone_number = request.form.get('phone_number')
    send_date = request.form.get('send_date')
    send_time = request.form.get('send_time')
    message_text = request.form.get('message', '✅ Your order placed successfully!')

    if not all([order_number, phone_number, send_date, send_time]):
        return jsonify({"status": "error", "message": "Missing required fields"}), 400

    datetime_str = f"{send_date} {send_time}"
    scheduled_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")

    scheduler.add_job(
        send_scheduled_whatsapp,
        'date',
        run_date=scheduled_datetime,
        args=[order_number, phone_number, message_text],
        id=f"{order_number}_{send_date}_{send_time}",
        replace_existing=True
    )

    return jsonify({"status": "success", "message": "Message scheduled."})

# =====================================================================
# --- Run Application ---
# =====================================================================

if __name__ == "__main__":
    if not scheduler.running:
        scheduler.start()
        print("[OK] Message scheduler started")

    print("Starting Flask server...")
    print("Your website is available at: http://127.0.0.1:8000")
    app.run(host='127.0.0.1', port=8000, debug=True)
