# Schedule Automatic WhatsApp Messages

Your app now supports scheduling automatic WhatsApp messages for specific dates and times!

## ✅ How to Schedule a Message

### Using cURL (Command Line):

```bash
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-001" \
  -d "phone_number=+918765432198" \
  -d "send_date=2025-11-21" \
  -d "send_time=15:00" \
  -d "message=✅ Your order placed successfully!"
```

### Using Python:

```python
import requests

data = {
    'order_number': 'ORD-001',
    'phone_number': '+918765432198',
    'send_date': '2025-11-21',
    'send_time': '15:00',
    'message': '✅ Your order placed successfully!'
}

response = requests.post('http://127.0.0.1:8000/schedule-message', data=data)
print(response.json())
```

### Using JavaScript/Fetch:

```javascript
const data = new FormData();
data.append('order_number', 'ORD-001');
data.append('phone_number', '+918765432198');
data.append('send_date', '2025-11-21');
data.append('send_time', '15:00');
data.append('message', '✅ Your order placed successfully!');

fetch('http://127.0.0.1:8000/schedule-message', {
  method: 'POST',
  body: data
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## 📋 Parameters

| Parameter | Format | Example | Required |
|-----------|--------|---------|----------|
| `order_number` | String | `ORD-001` | Yes |
| `phone_number` | E.164 format | `+918765432198` | Yes |
| `send_date` | YYYY-MM-DD | `2025-11-21` | Yes |
| `send_time` | HH:MM (24-hour) | `15:00` | Yes |
| `message` | String | `✅ Your order placed successfully!` | No (default provided) |

---

## 🎯 Example: Schedule for November 21 at 3 PM

**Date:** November 21, 2025
**Time:** 3:00 PM (15:00 in 24-hour format)

```bash
curl -X POST http://127.0.0.1:8000/schedule-message \
  -d "order_number=ORD-001" \
  -d "phone_number=+918765432198" \
  -d "send_date=2025-11-21" \
  -d "send_time=15:00" \
  -d "message=✅ Your order placed successfully!"
```

---

## ✅ Response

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

## 🔍 Check Scheduled Messages

Look at your Flask console output. You should see:

```
✅ Message scheduled for ORD-001
   Date: 2025-11-21, Time: 15:00
   Phone: +918765432198
```

---

## ⏰ How It Works

1. **You schedule a message** with specific date and time
2. **Flask app stores the job** in the scheduler
3. **At the scheduled time**, the app automatically sends the WhatsApp message
4. **Customer receives** the "Your order placed successfully" message

---

## 📝 Important Notes

- **Flask app must be running** for scheduled messages to work
- **Keep the Flask window open** - don't close it
- **Phone number must be in E.164 format** (e.g., +918765432198)
- **Time is in 24-hour format** (15:00 = 3 PM)
- **Date format is YYYY-MM-DD** (2025-11-21 = November 21, 2025)

---

## 🆘 Troubleshooting

**Message not sent?**
1. Check Flask app is running
2. Verify phone number is correct
3. Check date/time format
4. Look at Flask console for errors

**Wrong time?**
- Make sure you're using 24-hour format
- 3 PM = 15:00
- 9 AM = 09:00

**Wrong date?**
- Use YYYY-MM-DD format
- November 21, 2025 = 2025-11-21

---

## 🚀 Next Steps

1. **Keep Flask app running**
2. **Schedule messages** using the endpoint
3. **Messages will be sent automatically** at the scheduled time
4. **Check Flask console** for confirmation

That's it! Your automatic message system is ready! 🎉
