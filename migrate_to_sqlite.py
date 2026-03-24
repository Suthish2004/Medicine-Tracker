"""
SQLite Database Migration Script
This script creates the SQLite database and migrates data from JSON files.
"""

import sqlite3
import json
import os
from datetime import datetime

# Database file path
DB_FILE = "medicine_store.db"

def get_db_connection():
    """Get database connection with row factory"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Create all necessary database tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            age INTEGER,
            loginTime TEXT,
            timestamp INTEGER
        )
    """)
    
    # Medicine Availability table (cities)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicine_availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            state TEXT,
            medicine_available INTEGER DEFAULT 1,
            delivery_time TEXT,
            pharmacy_count INTEGER DEFAULT 0
        )
    """)
    
    # Medicine Schedules table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicine_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            patient_name TEXT NOT NULL,
            medicine TEXT NOT NULL,
            delivery_date TEXT,
            frequency TEXT,
            duration INTEGER,
            status TEXT DEFAULT 'active',
            notes TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    # Medicine Kits table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicine_kits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            kit_type TEXT NOT NULL,
            kit_name TEXT NOT NULL,
            quantity INTEGER DEFAULT 1,
            details TEXT,
            status TEXT DEFAULT 'requested',
            request_date TEXT,
            delivery_date TEXT,
            notes TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    # Medicine Orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicine_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            order_number TEXT UNIQUE,
            patient_name TEXT,
            order_date TEXT,
            delivery_date TEXT,
            status TEXT DEFAULT 'pending',
            payment_status TEXT DEFAULT 'pending',
            delivery_address TEXT,
            phone_number TEXT,
            notes TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    # Order Items table (for medicines in orders)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            quantity INTEGER DEFAULT 1,
            price REAL DEFAULT 0.0,
            subtotal REAL DEFAULT 0.0,
            FOREIGN KEY (order_id) REFERENCES medicine_orders (id)
        )
    """)
    
    # Scheduled Messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scheduled_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            schedule_id INTEGER,
            phone_number TEXT,
            message TEXT,
            scheduled_time TEXT,
            status TEXT DEFAULT 'pending',
            sent_at TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (schedule_id) REFERENCES medicine_schedules (id)
        )
    """)
    
    conn.commit()
    print("Database tables created successfully!")
    conn.close()

def migrate_login_data():
    """Migrate login_data.json to users table"""
    try:
        with open('login_data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        users = data.get('users', [])
        for user in users:
            cursor.execute("""
                INSERT OR REPLACE INTO users (id, username, email, phone, age, loginTime, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user.get('id'), user.get('username'), user.get('email'), 
                  user.get('phone'), user.get('age'), user.get('loginTime'), 
                  user.get('timestamp')))
        
        conn.commit()
        print(f"Migrated {len(users)} users from login_data.json")
        conn.close()
    except Exception as e:
        print(f"Error migrating login data: {e}")

def migrate_availability_data():
    """Migrate medicine_availability.json to medicine_availability table"""
    try:
        with open('medicine_availability.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cities = data.get('cities', [])
        for city in cities:
            cursor.execute("""
                INSERT OR REPLACE INTO medicine_availability 
                (id, name, state, medicine_available, delivery_time, pharmacy_count)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (city.get('id'), city.get('name'), city.get('state'), 
                  1 if city.get('medicine_available') else 0,
                  city.get('delivery_time'), city.get('pharmacy_count')))
        
        conn.commit()
        print(f"Migrated {len(cities)} cities from medicine_availability.json")
        conn.close()
    except Exception as e:
        print(f"Error migrating availability data: {e}")

def migrate_schedules_data():
    """Migrate medicine_schedules.json to medicine_schedules table"""
    try:
        with open('medicine_schedules.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        users_data = data.get('users', {})
        count = 0
        for user_id_str, user_data in users_data.items():
            user_id = int(user_id_str)
            username = user_data.get('username', '')
            schedules = user_data.get('schedules', [])
            
            for schedule in schedules:
                cursor.execute("""
                    INSERT INTO medicine_schedules 
                    (user_id, username, patient_name, medicine, delivery_date, frequency, 
                     duration, status, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (user_id, username, schedule.get('patientName'), 
                      schedule.get('medicine'), schedule.get('deliveryDate'),
                      schedule.get('frequency'), schedule.get('duration'),
                      schedule.get('status', 'active'), schedule.get('notes'),
                      schedule.get('createdAt')))
                count += 1
        
        conn.commit()
        print(f"Migrated {count} schedules from medicine_schedules.json")
        conn.close()
    except Exception as e:
        print(f"Error migrating schedules data: {e}")

def migrate_kits_data():
    """Migrate medicine_kits.json to medicine_kits table"""
    try:
        with open('medicine_kits.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        users_data = data.get('users', {})
        count = 0
        for user_id_str, user_data in users_data.items():
            user_id = int(user_id_str)
            username = user_data.get('username', '')
            kits = user_data.get('kits', [])
            
            for kit in kits:
                cursor.execute("""
                    INSERT INTO medicine_kits 
                    (user_id, username, kit_type, kit_name, quantity, details, 
                     status, request_date, delivery_date, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (user_id, username, kit.get('kitType'), kit.get('kitName'),
                      kit.get('quantity'), kit.get('details'), kit.get('status'),
                      kit.get('requestDate'), kit.get('deliveryDate'), 
                      kit.get('notes'), kit.get('createdAt')))
                count += 1
        
        conn.commit()
        print(f"Migrated {count} kits from medicine_kits.json")
        conn.close()
    except Exception as e:
        print(f"Error migrating kits data: {e}")

def migrate_orders_data():
    """Migrate medicine_orders.json to medicine_orders and order_items tables"""
    try:
        with open('medicine_orders.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        users_data = data.get('users', {})
        count = 0
        for user_id_str, user_data in users_data.items():
            user_id = int(user_id_str)
            username = user_data.get('username', '')
            orders = user_data.get('orders', [])
            
            for order in orders:
                # Get order number - handle both 'orderNumber' and 'id'
                order_number = order.get('orderNumber', f"ORD-{order.get('id', '')}")
                
                cursor.execute("""
                    INSERT OR IGNORE INTO medicine_orders 
                    (user_id, username, order_number, patient_name, order_date, 
                     delivery_date, status, payment_status, delivery_address, 
                     phone_number, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (user_id, username, order_number, order.get('patientName'),
                      order.get('orderDate'), order.get('deliveryDate'),
                      order.get('status', 'pending'), order.get('paymentStatus', 'pending'),
                      order.get('deliveryAddress'), order.get('phoneNumber'),
                      order.get('notes'), order.get('createdAt')))
                
                if cursor.lastrowid == 0:
                    # Order already exists, skip items
                    continue
                
                order_id = cursor.lastrowid
                
                # Migrate order items
                medicines = order.get('medicines', [])
                for med in medicines:
                    name = med.get('name', med.get('product_name', 'Unknown'))
                    qty = med.get('quantity', 1)
                    price = med.get('price', 0.0)
                    subtotal = med.get('subtotal', price * qty)
                    
                    cursor.execute("""
                        INSERT INTO order_items 
                        (order_id, name, quantity, price, subtotal)
                        VALUES (?, ?, ?, ?, ?)
                    """, (order_id, name, qty, price, subtotal))
                
                count += 1
        
        conn.commit()
        print(f"Migrated {count} orders from medicine_orders.json")
        conn.close()
    except Exception as e:
        print(f"Error migrating orders data: {e}")

def migrate_scheduled_messages():
    """Migrate scheduled_messages.json to scheduled_messages table"""
    try:
        with open('scheduled_messages.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not data:
            print("No scheduled_messages.json found, skipping...")
            return
            
        conn = get_db_connection()
        cursor = conn.cursor()
        
        messages = data.get('messages', [])
        for msg in messages:
            cursor.execute("""
                INSERT INTO scheduled_messages 
                (user_id, schedule_id, phone_number, message, scheduled_time, 
                 status, sent_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (msg.get('userId'), msg.get('scheduleId'), msg.get('phoneNumber'),
                  msg.get('message'), msg.get('scheduledTime'), msg.get('status', 'pending'),
                  msg.get('sentAt'), msg.get('createdAt')))
        
        conn.commit()
        print(f"Migrated {len(messages)} scheduled messages")
        conn.close()
    except FileNotFoundError:
        print("scheduled_messages.json not found, skipping...")
    except Exception as e:
        print(f"Error migrating scheduled messages: {e}")

def run_migration():
    """Run all migrations"""
    print("Starting SQLite database migration...")
    print("=" * 50)
    
    # Create tables
    create_tables()
    
    # Migrate data
    migrate_login_data()
    migrate_availability_data()
    migrate_schedules_data()
    migrate_kits_data()
    migrate_orders_data()
    migrate_scheduled_messages()
    
    print("=" * 50)
    print("Migration completed successfully!")

def test_database():
    """Test the database by querying some data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("\nDatabase Contents:")
    print("=" * 50)
    
    # Users
    cursor.execute("SELECT COUNT(*) as count FROM users")
    print(f"Users: {cursor.fetchone()[0]}")
    
    # Medicine Availability
    cursor.execute("SELECT COUNT(*) as count FROM medicine_availability")
    print(f"Cities: {cursor.fetchone()[0]}")
    
    # Schedules
    cursor.execute("SELECT COUNT(*) as count FROM medicine_schedules")
    print(f"Schedules: {cursor.fetchone()[0]}")
    
    # Kits
    cursor.execute("SELECT COUNT(*) as count FROM medicine_kits")
    print(f"Kits: {cursor.fetchone()[0]}")
    
    # Orders
    cursor.execute("SELECT COUNT(*) as count FROM medicine_orders")
    print(f"Orders: {cursor.fetchone()[0]}")
    
    conn.close()

if __name__ == "__main__":
    run_migration()
    test_database()
