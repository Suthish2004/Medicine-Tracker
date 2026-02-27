"""
Simple Python tunnel to expose your local Flask app
No external dependencies needed - works with your existing setup
"""

import socket
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request
import json

# Configuration
LOCAL_PORT = 8000
TUNNEL_PORT = 9000

class TunnelHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        """Forward POST requests to local Flask app"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            # Forward to local Flask app
            req = urllib.request.Request(
                f'http://127.0.0.1:{LOCAL_PORT}{self.path}',
                data=body,
                headers=dict(self.headers)
            )
            
            with urllib.request.urlopen(req) as response:
                response_body = response.read()
                
            self.send_response(response.status)
            for header, value in response.headers.items():
                self.send_header(header, value)
            self.end_headers()
            self.wfile.write(response_body)
            
        except Exception as e:
            print(f"Error: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Internal Server Error")
    
    def do_GET(self):
        """Forward GET requests to local Flask app"""
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{LOCAL_PORT}{self.path}') as response:
                response_body = response.read()
                
            self.send_response(response.status)
            for header, value in response.headers.items():
                self.send_header(header, value)
            self.end_headers()
            self.wfile.write(response_body)
            
        except Exception as e:
            print(f"Error: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Internal Server Error")
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass

def start_tunnel():
    """Start the tunnel server"""
    server = HTTPServer(('127.0.0.1', TUNNEL_PORT), TunnelHandler)
    print(f"Tunnel server running on http://127.0.0.1:{TUNNEL_PORT}")
    print("Forwarding to local Flask app on port 8000")
    server.serve_forever()

if __name__ == '__main__':
    print("=" * 60)
    print("LOCAL TUNNEL - For Testing Only")
    print("=" * 60)
    print()
    print("This tunnel works ONLY on your local network")
    print()
    print("To use with Twilio:")
    print("1. Make sure your Flask app is running on port 8000")
    print("2. This tunnel will run on http://127.0.0.1:9000")
    print("3. For Twilio webhook, you need a PUBLIC URL")
    print()
    print("For PUBLIC access, use one of these:")
    print("- Ask your ISP for a static public IP")
    print("- Use a VPS/Cloud server")
    print("- Use Twilio's built-in testing features")
    print()
    print("=" * 60)
    print()
    
    try:
        start_tunnel()
    except KeyboardInterrupt:
        print("\nTunnel stopped.")
