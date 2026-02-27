"""
Schedule automatic WhatsApp messages for specific dates and times
"""

import os
import json
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from twilio.rest import Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

ACCOUNT_SID = os.getenv("ACCOUNT_SID")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")
TWILIO_WHATSAPP_SANDBOX_NUMBER = "whatsapp:+14155238886"

client = Client(ACCOUNT_SID, AUTH_TOKEN)

def load_orders_from_file():
    """Load orders from medicine_orders.json"""
    try:
        with open("medicine_orders.json", 'r') as f:
            data = json.load(f)
            return data.get('users', {})
    except Exception as e:
        print(f"Error loading orders: {e}")
    return {}

def send_scheduled_message(order_number, phone_number):
    """Send WhatsApp message to customer"""
    try:
        whatsapp_number = f"whatsapp:{phone_number}"
        message_text = f"✅ Your order placed successfully!\nOrder Number: {order_number}\nStatus: confirmed"
        
        message = client.messages.create(
            body=message_text,
            from_=TWILIO_WHATSAPP_SANDBOX_NUMBER,
            to=whatsapp_number
        )
        print(f"✅ Message sent to {phone_number} for order {order_number}")
        print(f"Message SID: {message.sid}")
        return True
    except Exception as e:
        print(f"❌ Error sending message: {e}")
        return False

def schedule_order_message(order_number, send_date, send_time, phone_number):
    """
    Schedule a message for a specific order
    
    Args:
        order_number: Order number (e.g., "ORD-001")
        send_date: Date as string (e.g., "2025-11-21")
        send_time: Time as string (e.g., "15:00" for 3 PM)
        phone_number: Customer's phone number
    """
    try:
        # Parse date and time
        datetime_str = f"{send_date} {send_time}"
        scheduled_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
        
        # Create scheduler
        scheduler = BackgroundScheduler()
        
        # Add job
        scheduler.add_job(
            send_scheduled_message,
            'date',
            run_date=scheduled_datetime,
            args=[order_number, phone_number],
            id=f"order_{order_number}_{send_date}_{send_time}"
        )
        
        # Start scheduler
        scheduler.start()
        
        print(f"✅ Scheduled message for {order_number}")
        print(f"   Date: {send_date}")
        print(f"   Time: {send_time}")
        print(f"   Phone: {phone_number}")
        
        return scheduler
    except Exception as e:
        print(f"❌ Error scheduling message: {e}")
        return None

def get_order_phone(order_number):
    """Get phone number for an order"""
    try:
        users = load_orders_from_file()
        for user_id, user_data in users.items():
            for order in user_data.get('orders', []):
                if order.get('orderNumber', '').upper() == order_number.upper():
                    return order.get('phoneNumber')
    except Exception as e:
        print(f"Error getting order phone: {e}")
    return None

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("WhatsApp Message Scheduler")
    print("=" * 60)
    print()
    
    # Example: Schedule message for November 21, 2025 at 3 PM
    order_num = "ORD-001"
    send_date = "2025-11-21"
    send_time = "15:00"  # 3 PM in 24-hour format
    
    # Get phone number from order
    phone = get_order_phone(order_num)
    
    if phone:
        print(f"Scheduling message for order {order_num}")
        print(f"Phone: {phone}")
        print()
        
        scheduler = schedule_order_message(order_num, send_date, send_time, phone)
        
        if scheduler:
            print()
            print("Scheduler is running. Press Ctrl+C to stop.")
            print()
            try:
                scheduler.start()
                # Keep the scheduler running
                import time
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                scheduler.shutdown()
                print("Scheduler stopped.")
    else:
        print(f"❌ Order {order_num} not found in database")
        print()
        print("Available orders:")
        users = load_orders_from_file()
        for user_id, user_data in users.items():
            for order in user_data.get('orders', []):
                print(f"  - {order.get('orderNumber')} (Phone: {order.get('phoneNumber')})")
