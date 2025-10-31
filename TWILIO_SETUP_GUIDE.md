# Twilio WhatsApp Integration Setup Guide

## ✅ What's Been Done

Your `app.py` is configured to:
- Read orders from `medicine_orders.json`
- Receive WhatsApp messages at `/whatsapp-order` endpoint
- Automatically reply "✅ Your order placed successfully!" when customer sends an order number

## 🔧 Complete Setup Instructions

### Step 1: Start ngrok (Expose Your Local App)

Open PowerShell and run:
```powershell
C:\ngrok\ngrok.exe http 8000
```

You'll see output like:
```
Session Status                online
Version                       3.x.x
Forwarding                    https://abc123def456.ngrok.io -> http://localhost:8000
```

**Copy the HTTPS URL** (e.g., `https://abc123def456.ngrok.io`)

### Step 2: Configure Twilio Webhook

1. Go to: https://console.twilio.com/
2. Navigate to: **Messaging > Try it out > Send a WhatsApp message**
3. Find the section: **"When a message comes in"**
4. Paste your ngrok URL with the endpoint:
   ```
   https://abc123def456.ngrok.io/whatsapp-order
   ```
5. Click **Save**

### Step 3: Start Your Flask App

In a new PowerShell window, navigate to your project folder and run:
```powershell
python app.py
```

You should see:
```
Starting Flask server...
Your website is available at: http://127.0.0.1:8000
```

### Step 4: Test It!

1. Send a WhatsApp message to: **+1 415-523-8886** (Twilio Sandbox number)
2. Type any order number from your database, e.g.: `ORD-001`
3. You should get instant reply: **"✅ Your order placed successfully!"**

## 📋 Available Order Numbers

From your `medicine_orders.json`:
- ORD-001 through ORD-035

## 🔄 How It Works

```
Customer WhatsApp → Twilio Sandbox → ngrok → Your Flask App (127.0.0.1:8000)
                                              ↓
                                    Searches medicine_orders.json
                                              ↓
Customer WhatsApp ← Twilio Sandbox ← ngrok ← Auto Reply
```

## ⚠️ Important Notes

- **ngrok URL changes** each time you restart it. Update Twilio webhook if needed.
- **Keep both windows open**: One for ngrok, one for Flask app
- **Sandbox expires in 72 hours**: You'll need to rejoin with `join XXXXXX`
- **Only works while both are running**: ngrok and Flask app must be active

## 🆘 Troubleshooting

**No reply received?**
1. Check ngrok is running and shows "online"
2. Check Flask app is running (no errors in console)
3. Verify webhook URL is correct in Twilio Console
4. Check Flask console for incoming messages

**Getting "permission" error?**
- Make sure you've joined the Sandbox first with `join XXXXXX`

**ngrok URL not working?**
- Restart ngrok and update the URL in Twilio Console
