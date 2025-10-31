# ✅ Scheduled Messages Setup Complete

Your app now supports **automatic WhatsApp messages** scheduled for specific dates and times!

## 🎯 What You Can Do Now

Send automatic "Your order placed successfully" messages on **November 21 at 3 PM** (or any date/time you want).

---

## 🚀 Quick Start

### Step 1: Restart Your Flask App

The app now has the scheduler built-in. Restart it:

```powershell
python app.py
```

You should see:
```
✅ Message scheduler started
Starting Flask server...
```

### Step 2: Schedule a Message

**Option A: Using the Web Form (Easiest)**

1. Open: `http://127.0.0.1:8000/schedule_message.html`
2. Fill in the form:
   - Order Number: `ORD-001`
   - Phone Number: `+918765432198`
   - Send Date: `2025-11-21`
   - Send Time: `15:00` (3 PM)
   - Message: (use default or customize)
3. Click "Schedule Message"

**Option B: Using cURL**

```bash
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-001" \
  -d "phone_number=+918765432198" \
  -d "send_date=2025-11-21" \
  -d "send_time=15:00"
```

**Option C: Using Python**

```python
import requests

requests.post('http://127.0.0.1:8000/schedule-message', data={
    'order_number': 'ORD-001',
    'phone_number': '+918765432198',
    'send_date': '2025-11-21',
    'send_time': '15:00'
})
```

### Step 3: Wait for the Scheduled Time

The message will be sent automatically at the scheduled date and time!

---

## 📋 Required Dependencies

Your app now uses `apscheduler`. Install it:

```powershell
pip install apscheduler
```

---

## 🔧 API Endpoint

**POST** `/schedule-message`

### Parameters:

| Parameter | Type | Format | Example | Required |
|-----------|------|--------|---------|----------|
| order_number | String | Any | ORD-001 | Yes |
| phone_number | String | E.164 | +918765432198 | Yes |
| send_date | String | YYYY-MM-DD | 2025-11-21 | Yes |
| send_time | String | HH:MM (24h) | 15:00 | Yes |
| message | String | Any | Custom message | No |

### Response:

**Success:**
```json
{
  "status": "success",
  "message": "Message scheduled for 2025-11-21 at 15:00",
  "job_id": "order_ORD-001_2025-11-21_15:00"
}
```

**Error:**
```json
{
  "status": "error",
  "message": "Missing required fields"
}
```

---

## 📝 Examples

### Schedule for November 21, 2025 at 3 PM

```bash
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-001" \
  -d "phone_number=+918765432198" \
  -d "send_date=2025-11-21" \
  -d "send_time=15:00" \
  -d "message=✅ Your order placed successfully!"
```

### Schedule for Tomorrow at 9 AM

```bash
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-002" \
  -d "phone_number=+918765432198" \
  -d "send_date=2025-10-31" \
  -d "send_time=09:00"
```

### Schedule Multiple Orders

```bash
# Order 1
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-001" \
  -d "phone_number=+918765432198" \
  -d "send_date=2025-11-21" \
  -d "send_time=15:00"

# Order 2
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-002" \
  -d "phone_number=+919876543210" \
  -d "send_date=2025-11-21" \
  -d "send_time=15:00"
```

---

## ⏰ Time Format Guide

**24-Hour Format:**
- 9:00 AM = `09:00`
- 12:00 PM (Noon) = `12:00`
- 3:00 PM = `15:00`
- 6:00 PM = `18:00`
- 11:59 PM = `23:59`

**Date Format:**
- November 21, 2025 = `2025-11-21`
- December 25, 2025 = `2025-12-25`

---

## ✅ How It Works

1. **You schedule a message** with date, time, and phone number
2. **Flask app stores the job** in the background scheduler
3. **At the scheduled time**, the app automatically:
   - Connects to Twilio
   - Sends the WhatsApp message
   - Logs the result
4. **Customer receives** the message

---

## 🔍 Monitor Scheduled Messages

Check your Flask console for logs:

```
✅ Message scheduled for ORD-001
   Date: 2025-11-21, Time: 15:00
   Phone: +918765432198

✅ Scheduled message sent to +918765432198 for order ORD-001
Message SID: SM1234567890abcdef
```

---

## 🆘 Troubleshooting

**Message not sent?**
- [ ] Flask app is running
- [ ] Twilio credentials are correct in `.env`
- [ ] Phone number is in E.164 format
- [ ] Date/time format is correct
- [ ] Customer has joined the Sandbox

**Wrong time?**
- Use 24-hour format (15:00 = 3 PM, not 3:00)

**Wrong date?**
- Use YYYY-MM-DD format (2025-11-21, not 21-11-2025)

**Phone number error?**
- Must start with `+` and country code
- Example: `+918765432198` (India)
- Example: `+12125551234` (USA)

---

## 📚 Files Created

- `app.py` - Updated with scheduler
- `schedule_message.html` - Web form for scheduling
- `SCHEDULE_MESSAGES_GUIDE.md` - Detailed guide
- `scheduled_messages.json` - Configuration file

---

## 🎉 You're All Set!

Your automatic message system is ready! 

**Next Steps:**
1. Install apscheduler: `pip install apscheduler`
2. Restart Flask app: `python app.py`
3. Schedule messages using the web form or API
4. Messages will be sent automatically!

**Questions?** Check `SCHEDULE_MESSAGES_GUIDE.md` for more details.
