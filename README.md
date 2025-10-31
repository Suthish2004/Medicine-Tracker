# Medicine Tracker Application

A comprehensive medicine tracking and ordering system with Twilio WhatsApp integration for automated order confirmations and scheduled reminders.

## Features

- 📱 **WhatsApp Integration** - Automated order confirmations via Twilio
- 📅 **Scheduled Messages** - Set up automatic reminders for medicine orders
- 🏥 **Medicine Management** - Track medicine availability, orders, and schedules
- 📦 **Medicine Kits** - Organize medicines into kits
- 👤 **User Profiles** - Manage user information and preferences
- 📊 **Admin Dashboard** - Comprehensive order and inventory management

## Tech Stack

- **Backend:** Python (Flask)
- **Frontend:** HTML, CSS, JavaScript
- **Database:** JSON-based storage
- **Integrations:** Twilio WhatsApp API
- **Scheduling:** APScheduler

## Installation

1. Clone the repository:
```bash
git clone https://github.com/vidya1974/vidya-.git
cd vidya-
```

2. Install Python dependencies:
```bash
pip install flask twilio python-dotenv apscheduler
```

3. Install Node dependencies:
```bash
npm install
```

4. Create a `.env` file with your Twilio credentials:
```
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

## Usage

1. Start the Flask application:
```bash
python app.py
```

2. Access the application at `http://localhost:5000`

3. For scheduling messages, use the web form at `/schedule_message.html`

## Key Files

- `app.py` - Main Flask application with Twilio integration
- `medicine_orders.json` - Order database
- `medicine_availability.json` - Medicine inventory
- `schedule_message.html` - Web form for scheduling messages
- `admin.html` - Admin dashboard

## Documentation

See the following guides for detailed setup instructions:
- `SCHEDULED_MESSAGES_SETUP.md` - Scheduled messaging setup
- `TWILIO_SETUP_GUIDE.md` - Twilio configuration
- `SETUP_COMPLETE.md` - Complete setup guide

## Security Note

⚠️ Never commit your `.env` file or Twilio credentials to version control.

## License

Private project - All rights reserved
