@echo off
echo ========================================
echo Starting ngrok for Twilio WhatsApp
echo ========================================
echo.
echo This will expose your local Flask app to Twilio
echo Keep this window open while testing
echo.
echo After ngrok starts:
echo 1. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
echo 2. Go to Twilio Console
echo 3. Set webhook to: https://your-url/whatsapp-order
echo 4. Start Flask app in another window
echo.
echo ========================================
cd /d "C:\Users\vidya\Documents\medicine tracker"
ngrok.exe http 8000
pause
