"""
Database Helper Module for SQLite Operations
This module provides functions to interact with the SQLite database.
"""

import sqlite3
import json
from datetime import datetime

DB_FILE = "medicine_store.db"

def get_db_connection():
    """Get database connection with row factory"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def dict_from_row(row):
    """Convert sqlite3.Row to dictionary"""
    if row is None:
        return None
    return dict(row)

# =====================================================================
# USER OPERATIONS
# =====================================================================

def get_all_users():
    """Get all users from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users ORDER BY id")
    users = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return users

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = dict_from_row(cursor.fetchone())
    conn.close()
    return user

def get_user_by_email(email):
    """Get user by email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = dict_from_row(cursor.fetchone())
    conn.close()
    return user

def create_user(username, email, phone, age):
    """Create a new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    timestamp = int(datetime.now().timestamp() * 1000)
    login_time = datetime.now().isoformat() + "Z"
    
    cursor.execute("""
        INSERT INTO users (username, email, phone, age, loginTime, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (username, email, phone, age, login_time, timestamp))
    
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return user_id

def update_user_login(user_id):
    """Update user's last login time"""
    conn = get_db_connection()
    cursor = conn.cursor()
    timestamp = int(datetime.now().timestamp() * 1000)
    login_time = datetime.now().isoformat() + "Z"
    
    cursor.execute("""
        UPDATE users SET loginTime = ?, timestamp = ? WHERE id = ?
    """, (login_time, timestamp, user_id))
    
    conn.commit()
    conn.close()

# =====================================================================
# MEDICINE AVAILABILITY OPERATIONS
# =====================================================================

def get_all_cities():
    """Get all cities from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicine_availability ORDER BY name")
    cities = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return cities

def get_city_by_name(name):
    """Get city by name"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicine_availability WHERE name = ?", (name.lower(),))
    city = dict_from_row(cursor.fetchone())
    conn.close()
    return city

def add_city(name, state, medicine_available, delivery_time, pharmacy_count):
    """Add a new city"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO medicine_availability 
        (name, state, medicine_available, delivery_time, pharmacy_count)
        VALUES (?, ?, ?, ?, ?)
    """, (name.lower(), state, 1 if medicine_available else 0, delivery_time, pharmacy_count))
    
    city_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return city_id

# =====================================================================
# MEDICINE SCHEDULE OPERATIONS
# =====================================================================

def get_schedules_by_user(user_id):
    """Get all schedules for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM medicine_schedules 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (user_id,))
    schedules = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return schedules

def get_schedule_by_id(schedule_id):
    """Get schedule by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicine_schedules WHERE id = ?", (schedule_id,))
    schedule = dict_from_row(cursor.fetchone())
    conn.close()
    return schedule

def create_schedule(user_id, username, patient_name, medicine, delivery_date, 
                   frequency, duration, notes):
    """Create a new schedule"""
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now().isoformat() + "Z"
    
    cursor.execute("""
        INSERT INTO medicine_schedules 
        (user_id, username, patient_name, medicine, delivery_date, frequency, 
         duration, status, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, username, patient_name, medicine, delivery_date, frequency,
          duration, 'active', notes, created_at))
    
    schedule_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return schedule_id

def update_schedule_status(schedule_id, status):
    """Update schedule status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE medicine_schedules SET status = ? WHERE id = ?
    """, (status, schedule_id))
    conn.commit()
    conn.close()

def delete_schedule(schedule_id):
    """Delete a schedule"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medicine_schedules WHERE id = ?", (schedule_id,))
    conn.commit()
    conn.close()

# =====================================================================
# MEDICINE KIT OPERATIONS
# =====================================================================

def get_kits_by_user(user_id):
    """Get all kits for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM medicine_kits 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (user_id,))
    kits = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return kits

def get_kit_by_id(kit_id):
    """Get kit by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicine_kits WHERE id = ?", (kit_id,))
    kit = dict_from_row(cursor.fetchone())
    conn.close()
    return kit

def create_kit(user_id, username, kit_type, kit_name, quantity, details, 
              request_date, delivery_date, notes):
    """Create a new kit"""
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now().isoformat() + "Z"
    
    cursor.execute("""
        INSERT INTO medicine_kits 
        (user_id, username, kit_type, kit_name, quantity, details, status,
         request_date, delivery_date, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, username, kit_type, kit_name, quantity, details, 'requested',
          request_date, delivery_date, notes, created_at))
    
    kit_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return kit_id

def update_kit_status(kit_id, status):
    """Update kit status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE medicine_kits SET status = ? WHERE id = ?
    """, (status, kit_id))
    conn.commit()
    conn.close()

# =====================================================================
# ORDER OPERATIONS
# =====================================================================

def get_orders_by_user(user_id):
    """Get all orders for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM medicine_orders 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (user_id,))
    
    orders = []
    for row in cursor.fetchall():
        order = dict_from_row(row)
        # Get order items
        cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],))
        order['medicines'] = [dict_from_row(item) for item in cursor.fetchall()]
        orders.append(order)
    
    conn.close()
    return orders

def get_order_by_number(order_number):
    """Get order by order number"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicine_orders WHERE order_number = ?", (order_number,))
    order = dict_from_row(cursor.fetchone())
    
    if order:
        cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],))
        order['medicines'] = [dict_from_row(item) for item in cursor.fetchall()]
    
    conn.close()
    return order

def create_order(user_id, username, patient_name, order_date, delivery_date,
                status, payment_status, delivery_address, phone_number, notes, medicines):
    """Create a new order"""
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now().isoformat() + "Z"
    
    # Generate order number
    cursor.execute("SELECT MAX(id) as max_id FROM medicine_orders")
    result = cursor.fetchone()
    next_id = (result['max_id'] or 0) + 1
    order_number = f"ORD-{next_id:03d}"
    
    cursor.execute("""
        INSERT INTO medicine_orders 
        (user_id, username, order_number, patient_name, order_date, delivery_date,
         status, payment_status, delivery_address, phone_number, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, username, order_number, patient_name, order_date, delivery_date,
          status, payment_status, delivery_address, phone_number, notes, created_at))
    
    order_id = cursor.lastrowid
    
    # Add order items
    for med in medicines:
        name = med.get('name', med.get('product_name', 'Unknown'))
        qty = med.get('quantity', 1)
        price = med.get('price', 0.0)
        subtotal = med.get('subtotal', price * qty)
        
        cursor.execute("""
            INSERT INTO order_items (order_id, name, quantity, price, subtotal)
            VALUES (?, ?, ?, ?, ?)
        """, (order_id, name, qty, price, subtotal))
    
    conn.commit()
    conn.close()
    
    return order_id, order_number

def update_order_status(order_number, status):
    """Update order status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE medicine_orders SET status = ? WHERE order_number = ?
    """, (status, order_number))
    conn.commit()
    conn.close()

# =====================================================================
# SCHEDULED MESSAGES OPERATIONS
# =====================================================================

def get_scheduled_messages_by_user(user_id):
    """Get all scheduled messages for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM scheduled_messages 
        WHERE user_id = ? 
        ORDER BY scheduled_time DESC
    """, (user_id,))
    messages = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return messages

def create_scheduled_message(user_id, schedule_id, phone_number, message, scheduled_time):
    """Create a new scheduled message"""
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now().isoformat() + "Z"
    
    cursor.execute("""
        INSERT INTO scheduled_messages 
        (user_id, schedule_id, phone_number, message, scheduled_time, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, schedule_id, phone_number, message, scheduled_time, 'pending', created_at))
    
    message_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return message_id

def update_message_status(message_id, status):
    """Update message status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    sent_at = datetime.now().isoformat() + "Z" if status == 'sent' else None
    
    cursor.execute("""
        UPDATE scheduled_messages SET status = ?, sent_at = ? WHERE id = ?
    """, (status, sent_at, message_id))
    conn.commit()
    conn.close()

# =====================================================================
# DATA EXPORT FOR BACKWARD COMPATIBILITY
# =====================================================================

def export_users_json():
    """Export users as JSON format for backward compatibility"""
    users = get_all_users()
    return {"users": users}

def export_schedules_json():
    """Export schedules as JSON format"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Group schedules by user
    users_schedules = {}
    cursor.execute("SELECT DISTINCT user_id FROM medicine_schedules")
    user_ids = [row['user_id'] for row in cursor.fetchall()]
    
    for user_id in user_ids:
        cursor.execute("""
            SELECT username FROM users WHERE id = ?
        """, (user_id,))
        user_row = cursor.fetchone()
        username = user_row['username'] if user_row else f"User {user_id}"
        
        cursor.execute("""
            SELECT * FROM medicine_schedules WHERE user_id = ?
        """, (user_id,))
        schedules = []
        for row in cursor.fetchall():
            schedule = dict_from_row(row)
            schedules.append({
                "id": schedule['id'],
                "patientName": schedule['patient_name'],
                "medicine": schedule['medicine'],
                "deliveryDate": schedule['delivery_date'],
                "frequency": schedule['frequency'],
                "duration": schedule['duration'],
                "createdAt": schedule['created_at'],
                "status": schedule['status'],
                "notes": schedule['notes']
            })
        
        users_schedules[str(user_id)] = {
            "userId": user_id,
            "username": username,
            "schedules": schedules,
            "nextScheduleId": len(schedules) + 1
        }
    
    conn.close()
    return {"users": users_schedules}

def export_kits_json():
    """Export kits as JSON format"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    users_kits = {}
    cursor.execute("SELECT DISTINCT user_id FROM medicine_kits")
    user_ids = [row['user_id'] for row in cursor.fetchall()]
    
    for user_id in user_ids:
        cursor.execute("""
            SELECT username FROM users WHERE id = ?
        """, (user_id,))
        user_row = cursor.fetchone()
        username = user_row['username'] if user_row else f"User {user_id}"
        
        cursor.execute("""
            SELECT * FROM medicine_kits WHERE user_id = ?
        """, (user_id,))
        kits = []
        for row in cursor.fetchall():
            kit = dict_from_row(row)
            kits.append({
                "id": kit['id'],
                "kitType": kit['kit_type'],
                "kitName": kit['kit_name'],
                "quantity": kit['quantity'],
                "details": kit['details'],
                "status": kit['status'],
                "requestDate": kit['request_date'],
                "deliveryDate": kit['delivery_date'],
                "notes": kit['notes'],
                "createdAt": kit['created_at']
            })
        
        users_kits[str(user_id)] = {
            "userId": str(user_id),
            "username": username,
            "kits": kits,
            "nextKitId": len(kits) + 1
        }
    
    conn.close()
    return {"users": users_kits}

def export_orders_json():
    """Export orders as JSON format"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    users_orders = {}
    cursor.execute("SELECT DISTINCT user_id FROM medicine_orders")
    user_ids = [row['user_id'] for row in cursor.fetchall()]
    
    for user_id in user_ids:
        cursor.execute("""
            SELECT username FROM users WHERE id = ?
        """, (user_id,))
        user_row = cursor.fetchone()
        username = user_row['username'] if user_row else f"User {user_id}"
        
        cursor.execute("""
            SELECT * FROM medicine_orders WHERE user_id = ?
        """, (user_id,))
        orders = []
        for row in cursor.fetchall():
            order = dict_from_row(row)
            
            # Get order items
            cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],))
            medicines = []
            for item in cursor.fetchall():
                medicines.append({
                    "name": item['name'],
                    "quantity": item['quantity'],
                    "price": item['price']
                })
            
            orders.append({
                "id": order['id'],
                "orderNumber": order['order_number'],
                "patientName": order['patient_name'],
                "medicines": medicines,
                "orderDate": order['order_date'],
                "deliveryDate": order['delivery_date'],
                "status": order['status'],
                "paymentStatus": order['payment_status'],
                "deliveryAddress": order['delivery_address'],
                "phoneNumber": order['phone_number'],
                "notes": order['notes'],
                "createdAt": order['created_at']
            })
        
        users_orders[str(user_id)] = {
            "userId": user_id,
            "username": username,
            "orders": orders,
            "nextOrderId": len(orders) + 1
        }
    
    conn.close()
    return {"users": users_orders}

def export_availability_json():
    """Export availability as JSON format"""
    cities = get_all_cities()
    return {"cities": cities}
