import os
import re
import json
import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from flask_cors import CORS
from dotenv import load_dotenv
from uuid import uuid4
from apscheduler.schedulers.background import BackgroundScheduler

# Import database module
import database

# Import blueprints from routes
from routes.health_routes import health_bp, medicine_bp, maps_bp
from routes.kits import kit_bp
from routes.auth_routes import auth_bp
from routes.profile_routes import profile_bp

# Import models and configure SQLAlchemy
from models import db, seed_medicines

app = Flask(__name__, template_folder='templates')
app.secret_key = os.getenv("SECRET_KEY", "medicine-tracker-secret-key-2024")

# Configure SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medicine_kit.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Configure Session for Remember Me Feature
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_REFRESH_EACH_REQUEST'] = True
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Create database tables
with app.app_context():
    db.create_all()
    # Seed sample medicines
    seed_medicines()

CORS(app)
load_dotenv()

# Register blueprints
app.register_blueprint(health_bp)
app.register_blueprint(medicine_bp)
app.register_blueprint(maps_bp)
app.register_blueprint(kit_bp, url_prefix='/kit')
app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)

# =====================================================================
# --- LOGIN REQUIRED DECORATOR ---
# =====================================================================

def login_required(f):
    """Decorator to require login for protected routes"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('serve_login'))
        # Prevent back button cache
        from flask import make_response
        response = make_response(f(*args, **kwargs))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    return decorated_function

# =====================================================================
# --- DATABASE INITIALIZATION ---
# =====================================================================

DATABASE_FILE = 'medicine_store.db'

def init_db():
    """Initialize the SQLite database with orders table"""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            user_name TEXT,
            user_email TEXT,
            user_phone TEXT,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            delivery_address TEXT,
            payment_method TEXT,
            order_date TEXT NOT NULL,
            delivery_date TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create order_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            product_id TEXT,
            product_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            category TEXT,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def get_db_connection():
    """Get a database connection"""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database on startup
init_db()

# --- TWILIO CREDENTIALS ---
ACCOUNT_SID = os.getenv("ACCOUNT_SID")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")
TWILIO_WHATSAPP_SANDBOX_NUMBER = "whatsapp:+14155238886"

client = Client(ACCOUNT_SID, AUTH_TOKEN) if all([ACCOUNT_SID, AUTH_TOKEN]) else None

if not client:
    print("!!! ERROR: Twilio ACCOUNT_SID or AUTH_TOKEN not found in .env file.")

# =====================================================================
# --- CART FUNCTIONS (Session-Based) ---
# =====================================================================

def get_cart():
    """Get cart from session"""
    if 'cart' not in session:
        session['cart'] = []
    return session['cart']

def save_cart(cart):
    """Save cart to session"""
    session['cart'] = cart
    session.modified = True

def generate_unique_id():
    """Generate a unique cart item ID"""
    return str(uuid4())

# =====================================================================
# --- CART API ROUTES ---
# =====================================================================

@app.route('/api/cart/add', methods=['POST'])
def api_cart_add():
    """Add item to cart"""
    try:
        data = request.get_json()
        
        # Validate required fields
        product_id = data.get('product_id')
        product_name = data.get('product_name')
        price = data.get('price')
        quantity = data.get('quantity', 1)
        category = data.get('category', 'main')
        
        if not product_id or not product_name or not price:
            return jsonify({"success": False, "message": "Missing required fields"}), 400
        
        # Validate price is a number
        try:
            price = float(price)
            if price <= 0:
                return jsonify({"success": False, "message": "Invalid price"}), 400
        except (ValueError, TypeError):
            return jsonify({"success": False, "message": "Invalid price format"}), 400
        
        # Get current cart
        cart = get_cart()
        
        # Check if item already exists in cart
        for item in cart:
            if item['product_id'] == product_id and item['category'] == category:
                # Update quantity
                item['quantity'] += quantity
                item['subtotal'] = item['price'] * item['quantity']
                save_cart(cart)
                return jsonify({
                    "success": True, 
                    "message": "Cart updated",
                    "cart_count": len(cart)
                })
        
        # Add new item to cart
        cart_item = {
            'id': generate_unique_id(),
            'product_id': product_id,
            'product_name': product_name,
            'price': price,
            'quantity': quantity,
            'subtotal': price * quantity,
            'category': category
        }
        cart.append(cart_item)
        save_cart(cart)
        
        return jsonify({
            "success": True, 
            "message": "Added to cart",
            "cart_count": len(cart)
        })
        
    except Exception as e:
        print(f"Error adding to cart: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/cart', methods=['GET'])
def api_cart_get():
    """Get cart items"""
    try:
        cart = get_cart()
        
        # Calculate grand total
        grand_total = sum(item.get('subtotal', 0) for item in cart)
        
        return jsonify({
            "success": True,
            "cart": cart,
            "cart_count": len(cart),
            "grand_total": grand_total
        })
    except Exception as e:
        print(f"Error getting cart: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/cart/update', methods=['POST'])
def api_cart_update():
    """Update cart item quantity"""
    try:
        data = request.get_json()
        item_id = data.get('item_id')
        quantity = data.get('quantity')
        
        if not item_id or quantity is None:
            return jsonify({"success": False, "message": "Missing required fields"}), 400
        
        try:
            quantity = int(quantity)
            if quantity < 1:
                # Remove item if quantity is less than 1
                return api_cart_remove_internal(item_id)
        except ValueError:
            return jsonify({"success": False, "message": "Invalid quantity"}), 400
        
        cart = get_cart()
        
        for item in cart:
            if item['id'] == item_id:
                item['quantity'] = quantity
                item['subtotal'] = item['price'] * quantity
                save_cart(cart)
                
                grand_total = sum(i.get('subtotal', 0) for i in cart)
                
                return jsonify({
                    "success": True,
                    "message": "Cart updated",
                    "cart": cart,
                    "grand_total": grand_total
                })
        
        return jsonify({"success": False, "message": "Item not found"}), 404
        
    except Exception as e:
        print(f"Error updating cart: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

def api_cart_remove_internal(item_id):
    """Internal function to remove item from cart"""
    cart = get_cart()
    cart = [item for item in cart if item['id'] != item_id]
    save_cart(cart)
    
    grand_total = sum(item.get('subtotal', 0) for item in cart)
    
    return jsonify({
        "success": True,
        "message": "Item removed",
        "cart": cart,
        "cart_count": len(cart),
        "grand_total": grand_total
    })

@app.route('/api/cart/remove', methods=['POST'])
def api_cart_remove():
    """Remove item from cart"""
    try:
        data = request.get_json()
        item_id = data.get('item_id')
        
        if not item_id:
            return jsonify({"success": False, "message": "Missing item_id"}), 400
        
        return api_cart_remove_internal(item_id)
        
    except Exception as e:
        print(f"Error removing from cart: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/cart/clear', methods=['POST'])
def api_cart_clear():
    """Clear entire cart"""
    try:
        save_cart([])
        return jsonify({
            "success": True,
            "message": "Cart cleared",
            "cart_count": 0
        })
    except Exception as e:
        print(f"Error clearing cart: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- CART PAGE ROUTE ---
# =====================================================================

@app.route('/cart')
@login_required
def serve_cart():
    """Serve cart page - requires login"""
    return render_template("user/cart.html")

@app.route('/api/user/login-status', methods=['GET'])
def api_login_status():
    """Check if user is logged in"""
    if 'user_id' in session:
        return jsonify({
            "logged_in": True,
            "user_id": session.get('user_id'),
            "username": session.get('username', ''),
            "email": session.get('email', ''),
            "phone": session.get('phone', '')
        })
    return jsonify({"logged_in": False}), 401

# --- JSON FILE PATHS ---
ORDERS_FILE = "medicine_orders.json"
LOGIN_FILE = "login_data.json"
KITS_FILE = "medicine_kits.json"
SCHEDULES_FILE = "medicine_schedules.json"
AVAILABILITY_FILE = "medicine_availability.json"

# =====================================================================
# --- EMAIL UTILITY FUNCTIONS ---
# =====================================================================

def send_email(to_email, subject, html_body):
    """
    Send HTML email to the given email address.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_body: HTML content of the email
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        email_user = os.getenv("EMAIL_USER")
        email_pass = os.getenv("EMAIL_PASS")
        
        if not email_user or not email_pass:
            print("Email credentials not configured. Email not sent.")
            return False
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = email_user
        msg['To'] = to_email
        
        # Attach HTML part
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        # Connect to Gmail SMTP and send
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(email_user, email_pass)
            server.sendmail(email_user, to_email, msg.as_string())
        
        print(f"Email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"Email sending failed: {e}")
        return False


def generate_order_email_html(order, user_name, store_name="Siddha Medicine Store"):
    """
    Generate HTML email for order confirmation.
    
    Args:
        order: Order dictionary containing order details
        user_name: Name of the user who placed the order
        store_name: Name of the store
    
    Returns:
        str: HTML formatted email body
    """
    order_number = order.get('orderNumber', order.get('order_id', 'N/A'))
    order_date = order.get('orderDate', 'N/A')
    delivery_date = order.get('deliveryDate', 'N/A')
    status = order.get('status', 'Pending')
    
    # Calculate total and build medicines list - support both old and new format
    medicines = order.get('medicines', order.get('items', []))
    medicines_html = []
    total_price = 0.0
    
    for med in medicines:
        name = med.get('name', med.get('product_name', 'Unknown'))
        qty = med.get('quantity', 0)
        price = med.get('price', 0.0)
        subtotal = med.get('subtotal', price * qty)
        total_price += subtotal
        medicines_html.append(f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #ddd;">{name}</td>
            <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: center;">{qty}</td>
            <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">₹{price:.2f}</td>
            <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">₹{subtotal:.2f}</td>
        </tr>
        """)
    
    medicines_rows = "".join(medicines_html) if medicines_html else "<tr><td colspan='4' style='padding: 10px;'>No items</td></tr>"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0;">
            <h1 style="color: white; margin: 0; text-align: center;">📦 Order Confirmation</h1>
        </div>
        
        <div style="background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
            <p>Dear <strong>{user_name}</strong>,</p>
            
            <p>Thank you for your order! We have received your order and it is being processed.</p>
            
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #333;">Order Details</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px 0; color: #666;"><strong>Order ID:</strong></td>
                        <td style="padding: 8px 0;">{order_number}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #666;"><strong>Order Date:</strong></td>
                        <td style="padding: 8px 0;">{order_date}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #666;"><strong>Delivery Date:</strong></td>
                        <td style="padding: 8px 0;">{delivery_date}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #666;"><strong>Status:</strong></td>
                        <td style="padding: 8px 0;"><span style="background: #ffc107; padding: 3px 10px; border-radius: 15px; font-size: 12px;">{status}</span></td>
                    </tr>
                </table>
            </div>
            
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #333;">Products</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <thead>
                        <tr style="background: #f5f5f5;">
                            <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Product</th>
                            <th style="padding: 10px; text-align: center; border-bottom: 2px solid #ddd;">Qty</th>
                            <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd;">Price</th>
                            <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd;">Subtotal</th>
                        </tr>
                    </thead>
                    <tbody>
                        {medicines_rows}
                    </tbody>
                    <tfoot>
                        <tr>
                            <td colspan="3" style="padding: 15px 10px; text-align: right; font-size: 18px;"><strong>Total:</strong></td>
                            <td style="padding: 15px 10px; text-align: right; font-size: 18px; color: #28a745;"><strong>₹{total_price:.2f}</strong></td>
                        </tr>
                    </tfoot>
                </table>
            </div>
            
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p style="margin: 0;"><strong>Store:</strong> {store_name}</p>
            </div>
            
            <p style="color: #666; font-size: 14px; margin-top: 30px;">
                If you have any questions, please contact us.
            </p>
            
            <p style="color: #666; margin-top: 30px;">
                Best regards,<br>
                <strong>{store_name}</strong>
            </p>
        </div>
        
        <div style="text-align: center; padding: 20px; color: #999; font-size: 12px;">
            <p>This is an automated email. Please do not reply.</p>
        </div>
    </body>
    </html>
    """
    return html


# =====================================================================
# --- TWILIO UTILITY FUNCTIONS ---
# =====================================================================

def format_phone_number(phone):
    """
    Convert phone number to +91 format if needed.
    Handles: 1234567890, 12345 67890, +91 1234567890, 0911234567890
    Returns: +91XXXXXXXXXX format
    """
    if not phone:
        return None
    
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    # If it starts with 91 and has 12 digits, remove 91
    if digits.startswith('91') and len(digits) == 12:
        digits = digits[2:]
    
    # If it doesn't start with 91, add it
    if not digits.startswith('91') and len(digits) == 10:
        digits = '91' + digits
    
    # Return in +91 format
    if len(digits) == 12 and digits.startswith('91'):
        return f"+{digits}"
    
    return phone  # Return original if can't convert


def send_sms(phone, message):
    """
    Send SMS to the given phone number.
    
    Args:
        phone: Phone number (will be converted to +91 format)
        message: Message body to send
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not client:
        print("Twilio client not configured. SMS not sent.")
        return False
    
    try:
        formatted_phone = format_phone_number(phone)
        if not formatted_phone:
            print(f"Invalid phone number: {phone}")
            return False
        
        # Use Twilio phone number from environment
        twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
        if not twilio_phone:
            print("TWILIO_PHONE_NUMBER not configured in .env")
            return False
        
        client.messages.create(
            body=message,
            from_=twilio_phone,
            to=formatted_phone
        )
        print(f"SMS sent successfully to {formatted_phone}")
        return True
    except Exception as e:
        print(f"SMS sending failed: {e}")
        return False


def send_whatsapp(phone, message):
    """
    Send WhatsApp message to the given phone number.
    
    Args:
        phone: Phone number (will be converted to +91 format)
        message: Message body to send
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not client:
        print("Twilio client not configured. WhatsApp not sent.")
        return False
    
    try:
        formatted_phone = format_phone_number(phone)
        if not formatted_phone:
            print(f"Invalid phone number: {phone}")
            return False
        
        whatsapp_number = f"whatsapp:{formatted_phone}"
        
        client.messages.create(
            body=message,
            from_=TWILIO_WHATSAPP_SANDBOX_NUMBER,
            to=whatsapp_number
        )
        print(f"WhatsApp sent successfully to {formatted_phone}")
        return True
    except Exception as e:
        print(f"WhatsApp sending failed: {e}")
        return False


def get_user_phone(user_id):
    """
    Get user's phone number from database.
    
    Args:
        user_id: User ID to look up
    
    Returns:
        str: Phone number or None if not found
    """
    try:
        user = database.get_user_by_id(int(user_id))
        if user:
            return user.get('phone')
    except Exception as e:
        print(f"Error getting user phone: {e}")
    return None


def get_user_name(user_id):
    """
    Get user's name from database.
    
    Args:
        user_id: User ID to look up
    
    Returns:
        str: Username or None if not found
    """
    try:
        user = database.get_user_by_id(int(user_id))
        if user:
            return user.get('username')
    except Exception as e:
        print(f"Error getting user name: {e}")
    return None


def generate_order_message(order, user_name, store_name="Siddha Medicine Store"):
    """
    Generate a formatted order confirmation message.
    
    Args:
        order: Order dictionary containing order details
        user_name: Name of the user who placed the order
        store_name: Name of the store (default: Siddha Medicine Store)
    
    Returns:
        str: Formatted message
    """
    order_number = order.get('orderNumber', order.get('order_id', 'N/A'))
    order_date = order.get('orderDate', 'N/A')
    delivery_date = order.get('deliveryDate', 'N/A')
    status = order.get('status', 'Pending')
    total_price = order.get('totalAmount', 0)
    
    # Get medicines from order - support both old and new format
    medicines = order.get('medicines', order.get('items', []))
    medicines_text = []
    
    # Use the total_price from order - don't recalculate
    for med in medicines:
        name = med.get('name', med.get('product_name', 'Unknown'))
        qty = med.get('quantity', 0)
        price = med.get('price', 0.0)
        subtotal = med.get('subtotal', price * qty)
        medicines_text.append(f"• {name} x{qty} = ₹{subtotal:.2f}")
    
    medicines_str = "\n".join(medicines_text) if medicines_text else "No items"
    
    message = f"""📦 ORDER CONFIRMATION

👤 Customer Name: {user_name}
🆔 Order ID: {order_number}
📅 Order Date: {order_date}

🛒 Products:
{medicines_str}

💰 Total: ₹{total_price:.2f}

🏪 {store_name}

Thank you for your order!"""
    
    return message


def send_order_notifications(user_id, order, user_name=None, user_phone=None, user_email=None):
    """
    Send SMS, WhatsApp, and Email notifications for an order.
    This function is called after successful order placement.
    
    Args:
        user_id: User ID who placed the order
        order: Order dictionary containing order details
        user_name: Name of the user (optional, will fetch from session/file if not provided)
        user_phone: Phone number (optional, will fetch from session/file if not provided)
        user_email: Email address (optional, will fetch from session/file if not provided)
    
    Returns:
        dict: Result with success status for each notification type
    """
    result = {
        'sms_sent': False,
        'whatsapp_sent': False,
        'email_sent': False,
        'errors': []
    }
    
    # Get user's phone from session or parameter or login data
    if not user_phone:
        user_phone = session.get('phone') if session else None
    if not user_phone:
        user_phone = get_user_phone(user_id)
    
    # Get user's email from session or parameter or login data
    if not user_email:
        user_email = session.get('email') if session else None
    if not user_email:
        user_email = get_user_email(user_id)
    
    if not user_phone:
        result['errors'].append("User phone number not found")
        print("Order notification failed: User phone not found")
    
    if not user_email:
        result['errors'].append("User email not found")
        print("Order notification failed: User email not found")
    
    # Get user's name
    if not user_name:
        user_name = session.get('username') if session else None
    if not user_name:
        user_name = get_user_name(user_id)
    if not user_name:
        user_name = order.get('patientName', 'Customer')
    
    # Generate formatted message
    store_name = os.getenv("STORE_NAME", "Siddha Medicine Store")
    message = generate_order_message(order, user_name, store_name)
    
    # Send SMS
    if user_phone:
        try:
            result['sms_sent'] = send_sms(user_phone, message)
        except Exception as e:
            result['errors'].append(f"SMS error: {str(e)}")
            print(f"SMS notification error: {e}")
    
    # Send WhatsApp
    if user_phone:
        try:
            result['whatsapp_sent'] = send_whatsapp(user_phone, message)
        except Exception as e:
            result['errors'].append(f"WhatsApp error: {str(e)}")
            print(f"WhatsApp notification error: {e}")
    
    # Send Email
    if user_email:
        try:
            email_html = generate_order_email_html(order, user_name, store_name)
            subject = f"Order Confirmation - {order.get('orderNumber', 'N/A')}"
            result['email_sent'] = send_email(user_email, subject, email_html)
        except Exception as e:
            result['errors'].append(f"Email error: {str(e)}")
            print(f"Email notification error: {e}")
    
    return result


def get_user_email(user_id):
    """
    Get user's email from login data.
    
    Args:
        user_id: User ID to look up
    
    Returns:
        str: Email or None if not found
    """
    try:
        login_data = load_json_file(LOGIN_FILE)
        for user in login_data.get('users', []):
            if str(user.get('id')) == str(user_id):
                return user.get('email')
    except Exception as e:
        print(f"Error getting user email: {e}")
    return None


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
    """Splash page - redirect to category if already logged in"""
    # If user is already logged in, skip splash and intro
    if 'user_id' in session:
        return redirect(url_for('serve_category'))
    # Otherwise show splash page
    return render_template("app.html")

@app.route('/intro')
def serve_intro():
    """Intro page - redirect to category if already logged in"""
    # If user is already logged in, skip intro
    if 'user_id' in session:
        return redirect(url_for('serve_category'))
    return render_template("user/1st.html")

@app.route('/login')
def serve_login():
    """Redirect to new login-v2 page"""
    return redirect(url_for('serve_login_v2'))

@app.route('/login-v2')
def serve_login_v2():
    """Enhanced login page with password and remember me"""
    if 'user_id' in session:
        return redirect(url_for('serve_category'))
    from flask import make_response
    response = make_response(render_template("user/login-v2.html"))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/register')
def serve_register():
    """Redirect to new register-v2 page"""
    return redirect(url_for('serve_register_v2'))

@app.route('/register-v2')
def serve_register_v2():
    """Enhanced registration page with password and email"""
    if 'user_id' in session:
        return redirect(url_for('serve_category'))
    return render_template("user/register-v2.html")

@app.route('/profile')
@login_required
def serve_profile():
    """User profile edit page"""
    return render_template("user/profile-edit.html")

@app.route('/logout')
def serve_logout():
    """Logout - clear session and redirect to login"""
    session.clear()
    # Prevent back button access by setting cache control headers
    from flask import make_response
    response = make_response(redirect(url_for('serve_login')))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/category')
@login_required
def serve_category():
    """Category page - requires login"""
    return render_template("user/category.html")

@app.route('/shop')
@login_required
def serve_shop():
    return render_template("user/shop.html")

@app.route('/medicine')
@login_required
def serve_medicine():
    return render_template("user/medicine.html")

@app.route('/kit')
@login_required
def serve_kit():
    """Legacy kit route - serve the My Kits page"""
    return render_template("user/kit.html")

@app.route('/order')
@login_required
def serve_order():
    return render_template("user/order.html")

@app.route('/order-success')
@login_required
def serve_order_success():
    return render_template("user/order-success.html")

@app.route('/siddha')
@login_required
def serve_siddha():
    return render_template("user/siddha.html")

@app.route('/diet')
@login_required
def serve_diet():
    return render_template("user/diet.html")

@app.route('/prescription')
@login_required
def serve_prescription():
    return render_template("user/prescription_scanner_main.html")

@app.route('/prescription-scanner')
@login_required
def serve_prescription_scanner():
    return render_template("user/prescription_scanner_main.html")

@app.route('/prescription-clean')
@login_required
def serve_prescription_clean():
    return render_template("user/prescription_clean.html")

@app.route('/my-kit')
@login_required
def serve_my_kit():
    """Serve the kit management page"""
    return render_template("user/kit.html")

@app.route('/schedule')
@login_required
def schedule():
    return render_template("user/schedule.html")

# =====================================================================
# --- LOGIN API ---
# =====================================================================

@app.route('/api/register', methods=['POST'])
def api_register():
    """Handle user registration and store in JSON"""
    try:
        data = request.get_json()
        username = data.get('username')
        phone = data.get('phone')
        email = data.get('email', '')
        age = data.get('age')
        
        if not username or not phone:
            return jsonify({"success": False, "message": "Name and phone are required"}), 400
        
        # Convert phone to +91 format
        phone = format_phone_number(phone) or phone
        
        # Load existing login data
        login_data = load_json_file(LOGIN_FILE)
        if 'users' not in login_data:
            login_data = {"users": [], "nextId": 1}
        
        # Check if user already exists (by phone)
        existing_user = None
        for user in login_data['users']:
            if user.get('phone') == phone:
                existing_user = user
                break
        
        if existing_user:
            # Update existing user
            existing_user['username'] = username
            existing_user['email'] = email
            existing_user['age'] = int(age) if age else None
            existing_user['registerTime'] = datetime.utcnow().isoformat() + 'Z'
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
                "age": int(age) if age else None,
                "loginTime": datetime.utcnow().isoformat() + 'Z',
                "registerTime": datetime.utcnow().isoformat() + 'Z',
                "timestamp": int(datetime.utcnow().timestamp() * 1000)
            }
            login_data['users'].append(new_user)
            login_data['nextId'] = user_id + 1
            user_id = new_user['id']
            is_new = True
        
        # Save to file
        if save_json_file(LOGIN_FILE, login_data):
            # Also store in session
            session['user_id'] = user_id
            session['phone'] = phone
            session['email'] = email
            session['username'] = username
            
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
            return jsonify({"success": False, "message": "Failed to save user data"}), 500
            
    except Exception as e:
        print(f"Error in register API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle user login - phone only, auto-register if new"""
    try:
        data = request.get_json()
        phone = data.get('phone')
        
        if not phone:
            return jsonify({"success": False, "message": "Phone number is required"}), 400
        
        # Convert phone to +91 format
        phone = format_phone_number(phone) or phone
        
        # Load existing login data
        login_data = load_json_file(LOGIN_FILE)
        if 'users' not in login_data:
            login_data = {"users": [], "nextId": 1}
        
        # Check if user already exists (by phone)
        existing_user = None
        for user in login_data['users']:
            if user.get('phone') == phone:
                existing_user = user
                break
        
        if existing_user:
            # Update login time for existing user
            existing_user['loginTime'] = datetime.utcnow().isoformat() + 'Z'
            existing_user['timestamp'] = int(datetime.utcnow().timestamp() * 1000)
            user_id = existing_user['id']
            username = existing_user.get('username', 'User')
            email = existing_user.get('email', '')
            age = existing_user.get('age')
            is_new = False
        else:
            # Auto-register new user with just phone
            user_id = login_data.get('nextId', 1)
            username = 'User'
            new_user = {
                "id": user_id,
                "username": username,
                "email": "",
                "phone": phone,
                "age": None,
                "loginTime": datetime.utcnow().isoformat() + 'Z',
                "registerTime": datetime.utcnow().isoformat() + 'Z',
                "timestamp": int(datetime.utcnow().timestamp() * 1000)
            }
            login_data['users'].append(new_user)
            login_data['nextId'] = user_id + 1
            user_id = new_user['id']
            is_new = True
        
        # Store in session
        session['user_id'] = user_id
        session['phone'] = phone
        session['email'] = email if 'email' in locals() else ''
        session['username'] = username if 'username' in locals() else 'User'
        
        # Save to file
        if save_json_file(LOGIN_FILE, login_data):
            return jsonify({
                "success": True,
                "userId": user_id,
                "user": {
                    "id": user_id,
                    "username": username if 'username' in locals() else 'User',
                    "email": email if 'email' in locals() else '',
                    "phone": phone,
                    "age": age if 'age' in locals() else None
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
            # Use SQLite database
            kits = database.get_kits_by_user(int(user_id))
            return jsonify({
                "success": True,
                "kits": kits,
                "userId": user_id
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            user_id = int(data.get('userId', '1'))
            
            # Get username
            user = database.get_user_by_id(user_id)
            username = user['username'] if user else f'User {user_id}'
            
            # Create kit in database
            kit_id = database.create_kit(
                user_id=user_id,
                username=username,
                kit_type=data.get('kitType', 'custom'),
                kit_name=data.get('kitName', 'Custom Kit'),
                quantity=data.get('quantity', 1),
                details=data.get('details', ''),
                request_date=data.get('requestDate', datetime.now().strftime('%Y-%m-%d')),
                delivery_date=data.get('deliveryDate', (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')),
                notes=data.get('notes', '')
            )
            
            # Get the created kit
            new_kit = database.get_kit_by_id(kit_id)
            
            return jsonify({"success": True, "kit": new_kit, "userId": user_id})
            
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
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
            # Use SQLite database
            schedules = database.get_schedules_by_user(int(user_id))
            
            # Return schedule data with common medicines and frequency options
            return jsonify({
                "success": True,
                "schedules": schedules,
                "userId": user_id,
                "commonMedicines": ["Paracetamol", "Ibuprofen", "Amoxicillin", "Cetirizine", "Omeprazole"],
                "frequencyOptions": ["Daily", "Weekly", "Monthly", "Yearly"]
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            user_id = int(data.get('userId', '1'))
            
            # Get username
            user = database.get_user_by_id(user_id)
            username = user['username'] if user else f'User {user_id}'
            
            # Create schedule in database
            schedule_id = database.create_schedule(
                user_id=user_id,
                username=username,
                patient_name=data.get('patientName', ''),
                medicine=data.get('medicine', ''),
                delivery_date=data.get('deliveryDate', ''),
                frequency=data.get('frequency', 'Daily'),
                duration=data.get('duration', 30),
                notes=data.get('notes', '')
            )
            
            # Get the created schedule
            new_schedule = database.get_schedule_by_id(schedule_id)
            
            return jsonify({"success": True, "schedule": new_schedule, "userId": user_id})
            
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
            # Use SQLite database
            orders = database.get_orders_by_user(int(user_id))
            return jsonify({
                "success": True,
                "orders": orders,
                "userId": user_id
            })
        
        elif request.method == 'POST':
            data = request.get_json()
            user_id = int(data.get('userId', '1'))
            
            # Get username
            user = database.get_user_by_id(user_id)
            username = user['username'] if user else f'User {user_id}'
            
            # Create order in database
            order_id, order_number = database.create_order(
                user_id=user_id,
                username=username,
                patient_name=data.get('patientName', ''),
                order_date=data.get('orderDate', datetime.now().strftime('%Y-%m-%d')),
                delivery_date=data.get('deliveryDate', (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')),
                status='Pending',
                payment_status='pending',
                delivery_address=data.get('deliveryAddress', ''),
                phone_number=data.get('phoneNumber', ''),
                notes=data.get('notes', ''),
                medicines=data.get('medicines', [])
            )
            
            # Get the created order
            new_order = database.get_order_by_number(order_number)
            
            # Send SMS and WhatsApp notifications after successful order
            notification_result = send_order_notifications(str(user_id), new_order)
            
            # Log notification status (but don't fail the order if notifications fail)
            if notification_result['sms_sent']:
                print(f"Order {order_number}: SMS notification sent")
            else:
                print(f"Order {order_number}: SMS notification failed - {notification_result.get('errors', [])}")
            
            if notification_result['whatsapp_sent']:
                print(f"Order {order_number}: WhatsApp notification sent")
            else:
                print(f"Order {order_number}: WhatsApp notification failed - {notification_result.get('errors', [])}")
            
            return jsonify({"success": True, "order": new_order, "userId": user_id})
            
    except Exception as e:
        print(f"Error in medicine orders API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- PRESCRIPTION SCANNING API ---
# =====================================================================

@app.route('/api/prescriptions', methods=['GET', 'POST'])
def api_prescriptions():
    """Get or create prescriptions"""
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return jsonify({"success": False, "message": "Please login first"}), 401
        
        user_id = session.get('user_id')
        
        if request.method == 'GET':
            # Get all prescriptions for the user
            from models import Prescription
            
            prescriptions = Prescription.query.filter_by(user_id=user_id).order_by(
                Prescription.created_at.desc()
            ).all()
            
            return jsonify({
                "success": True,
                "prescriptions": [p.to_dict() for p in prescriptions],
                "count": len(prescriptions)
            })
        
        elif request.method == 'POST':
            # Create new prescription
            from models import Prescription, db
            import json
            
            data = request.get_json()
            
            # Validate required fields
            medicines = data.get('medicines', [])
            if not medicines:
                return jsonify({
                    "success": False, 
                    "message": "No medicines provided"
                }), 400
            
            # Create prescription record
            prescription = Prescription(
                user_id=user_id,
                medicines_json=json.dumps(medicines),
                ocr_confidence=data.get('ocr_confidence'),
                notes=data.get('notes', ''),
                status='pending'
            )
            
            db.session.add(prescription)
            db.session.commit()
            
            return jsonify({
                "success": True,
                "prescription": prescription.to_dict(),
                "prescription_id": prescription.id
            }), 201
        
    except Exception as e:
        print(f"Error in prescriptions API: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/prescriptions/<int:prescription_id>', methods=['GET'])
def api_prescription_detail(prescription_id):
    """Get a specific prescription"""
    try:
        if 'user_id' not in session:
            return jsonify({"success": False, "message": "Please login first"}), 401
        
        from models import Prescription
        
        user_id = session.get('user_id')
        prescription = Prescription.query.filter_by(
            id=prescription_id,
            user_id=user_id
        ).first()
        
        if not prescription:
            return jsonify({
                "success": False,
                "message": "Prescription not found"
            }), 404
        
        return jsonify({
            "success": True,
            "prescription": prescription.to_dict()
        })
        
    except Exception as e:
        print(f"Error in prescription detail: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# =====================================================================
# --- CART-BASED ORDER API ---
# =====================================================================

@app.route('/api/orders/place', methods=['POST'])
def api_place_order():
    """Place order using cart items"""
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return jsonify({"success": False, "message": "Please login first"}), 401
        
        # Get cart items
        cart = get_cart()
        
        if not cart:
            return jsonify({"success": False, "message": "Cart is empty"}), 400
        
        # Get user data from session
        user_id = session.get('user_id')
        user_name = session.get('username', '')
        user_email = session.get('email', '')
        user_phone = session.get('phone', '')
        
        # Get form/order data
        data = request.get_json()
        delivery_address = data.get('delivery_address', '')
        payment_method = data.get('payment_method', 'Cash on Delivery')
        notes = data.get('notes', '')
        
        # Calculate total from cart (server-side validation)
        total_amount = sum(item.get('subtotal', 0) for item in cart)
        
        if total_amount <= 0:
            return jsonify({"success": False, "message": "Invalid order total"}), 400
        
        # Generate unique order ID
        order_id = f"ORD-{datetime.now().strftime('%Y%m%d')}-{str(uuid4())[:8].upper()}"
        
        order_date = datetime.now().strftime('%Y-%m-%d')
        delivery_date = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        
        # Save order to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Insert order into medicine_orders table
        cursor.execute('''
            INSERT INTO medicine_orders (user_id, username, order_number, patient_name,
                             order_date, delivery_date, status, payment_status,
                             delivery_address, phone_number, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, user_name, order_id, user_name, order_date, delivery_date,
              'pending', 'pending', delivery_address, user_phone, notes, datetime.now()))
        
        # Get the order ID from the database
        order_db_id = cursor.lastrowid
        
        # Insert order items
        for item in cart:
            cursor.execute('''
                INSERT INTO order_items (order_id, name, price, quantity, subtotal)
                VALUES (?, ?, ?, ?, ?)
            ''', (order_db_id, item.get('product_name'), item.get('price'),
                  item.get('quantity'), item.get('subtotal')))
        
        conn.commit()
        conn.close()
        
        # Create order object for notifications
        order_data = {
            'orderNumber': order_id,
            'orderDate': order_date,
            'deliveryDate': delivery_date,
            'status': 'Pending',
            'totalAmount': total_amount,
            'medicines': [
                {
                    'name': item.get('product_name'),
                    'quantity': item.get('quantity'),
                    'price': item.get('price'),
                    'subtotal': item.get('subtotal')
                }
                for item in cart
            ]
        }
        
        # Send notifications
        notification_result = send_order_notifications(user_id, order_data, user_name, user_phone, user_email)
        
        # Clear cart after successful order
        save_cart([])
        
        return jsonify({
            "success": True,
            "message": "Order placed successfully",
            "order_id": order_id,
            "order": order_data,
            "notifications": notification_result
        })
        
    except Exception as e:
        print(f"Error placing order: {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/orders', methods=['GET'])
def api_get_orders():
    """Get user's orders"""
    try:
        if 'user_id' not in session:
            return jsonify({"success": False, "message": "Please login first"}), 401
        
        user_id = session.get('user_id')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get orders from medicine_orders table
        cursor.execute('''
            SELECT * FROM medicine_orders WHERE user_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        orders = cursor.fetchall()
        
        # Get order items for each order
        result = []
        for order in orders:
            cursor.execute('''
                SELECT * FROM order_items WHERE order_id = ?
            ''', (order['id'],))
            items = cursor.fetchall()
            
            order_dict = {
                'order_id': order['order_number'],
                'user_name': order['username'],
                'user_email': '',
                'user_phone': order['phone_number'],
                'total_amount': sum(item['subtotal'] for item in items),
                'status': order['status'],
                'delivery_address': order['delivery_address'],
                'payment_method': '',
                'order_date': order['order_date'],
                'delivery_date': order['delivery_date'],
                'notes': order['notes'],
                'created_at': order['created_at'],
                'items': [dict(item) for item in items]
            }
            result.append(order_dict)
        
        conn.close()
        
        return jsonify({
            "success": True,
            "orders": result
        })
        
    except Exception as e:
        print(f"Error getting orders: {e}")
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
        # Use SQLite database
        cities = database.get_all_cities()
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

