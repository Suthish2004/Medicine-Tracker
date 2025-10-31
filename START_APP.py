"""
Simple Python script to start your Flask app and show setup instructions
No ngrok needed - use alternative methods
"""

import subprocess
import sys
import os

print("=" * 70)
print("MEDICINE TRACKER - TWILIO WHATSAPP SETUP")
print("=" * 70)
print()

print("⚠️  Windows Defender is blocking ngrok. Using alternative setup...")
print()

print("OPTION 1: Use Cloudflare Tunnel (Recommended)")
print("-" * 70)
print("1. Install Cloudflare Tunnel:")
print("   pip install cloudflared")
print()
print("2. In a new terminal, run:")
print("   cloudflared tunnel --url http://localhost:8000")
print()
print("3. Copy the URL it shows (e.g., https://abc123.trycloudflare.com)")
print()
print("4. Go to Twilio Console:")
print("   https://console.twilio.com/")
print("   Messaging > Try it out > Send a WhatsApp message")
print("   Set 'When a message comes in' to:")
print("   https://your-url/whatsapp-order")
print()

print("OPTION 2: Use Localtunnel")
print("-" * 70)
print("1. Install localtunnel:")
print("   npm install -g localtunnel")
print()
print("2. In a new terminal, run:")
print("   lt --port 8000")
print()
print("3. Copy the URL it shows")
print()
print("4. Configure Twilio webhook as above")
print()

print("=" * 70)
print("Starting Flask App Now...")
print("=" * 70)
print()

os.chdir(os.path.dirname(os.path.abspath(__file__)))

try:
    subprocess.run([sys.executable, "app.py"])
except KeyboardInterrupt:
    print("\nApp stopped.")
except Exception as e:
    print(f"Error: {e}")
