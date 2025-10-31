# Troubleshooting: WhatsApp Reply Not Coming

## ✅ Checklist - Do ALL of These:

### 1. **Is ngrok Running?**
- [ ] Double-click `START_NGROK.bat`
- [ ] You should see a window with "Forwarding" URL
- [ ] Keep this window OPEN

### 2. **Is Flask App Running?**
- [ ] Open PowerShell in your medicine tracker folder
- [ ] Run: `python app.py`
- [ ] You should see: "Starting Flask server..."
- [ ] Keep this window OPEN

### 3. **Get Your ngrok URL**
- [ ] Look at the ngrok window
- [ ] Find the line: `Forwarding    https://abc123def456.ngrok.io -> http://localhost:8000`
- [ ] Copy the HTTPS URL: `https://abc123def456.ngrok.io`

### 4. **Configure Twilio Webhook** (MOST IMPORTANT!)
- [ ] Go to: https://console.twilio.com/
- [ ] Click: **Messaging**
- [ ] Click: **Try it out**
- [ ] Click: **Send a WhatsApp message**
- [ ] Find the field: **"When a message comes in"**
- [ ] **CLEAR any existing URL**
- [ ] Paste your ngrok URL with endpoint: `https://abc123def456.ngrok.io/whatsapp-order`
- [ ] Click **Save**

### 5. **Test the Connection**
- [ ] Send WhatsApp message to: **+1 415-523-8886**
- [ ] Type: `ORD-001`
- [ ] Wait 5 seconds
- [ ] Check if you get a reply

## 🔍 If Still No Reply:

### Check Flask Console
Look at the Flask app window. You should see:
```
Incoming message from: whatsapp:+918015251243, Body: ORD-001
Replying to whatsapp:+918015251243 with: ✅ Your order placed successfully!
```

If you DON'T see this message, then **Twilio is not sending to your webhook**.

### Check Twilio Logs
1. Go to https://console.twilio.com/
2. Click: **Logs**
3. Look for recent messages
4. Check if there are any errors

### Verify Webhook URL
1. In Twilio Console, go to **Messaging > Try it out > Send a WhatsApp message**
2. Scroll down to **"When a message comes in"**
3. Make sure it shows: `https://your-ngrok-url/whatsapp-order`
4. NOT just `https://your-ngrok-url`
5. NOT `http://` (must be `https://`)

## 📝 Common Mistakes

❌ **Wrong:** `http://abc123.ngrok.io/whatsapp-order` (http instead of https)
✅ **Correct:** `https://abc123.ngrok.io/whatsapp-order`

❌ **Wrong:** `https://abc123.ngrok.io` (missing /whatsapp-order)
✅ **Correct:** `https://abc123.ngrok.io/whatsapp-order`

❌ **Wrong:** Old ngrok URL (ngrok URL changes each time you restart)
✅ **Correct:** Update with new URL every time you restart ngrok

## 🆘 Still Not Working?

Try this test:
1. Open browser and go to: `https://your-ngrok-url/` 
2. You should see your Flask app homepage
3. If you get "Connection refused" - Flask app is not running
4. If you get "Connection timeout" - ngrok is not running

Let me know what you see in the Flask console!
