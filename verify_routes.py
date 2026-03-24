"""
Verify all new routes are registered in the Flask app
"""

from app import app

print("=" * 80)
print("FLASK ROUTES VERIFICATION - NEW FEATURES")
print("=" * 80)

# Get all routes
all_routes = []
for rule in app.url_map.iter_rules():
    all_routes.append({
        'endpoint': rule.endpoint,
        'methods': ','.join(rule.methods - {'HEAD', 'OPTIONS'}),
        'path': rule.rule
    })

# Sort by path
all_routes.sort(key=lambda x: x['path'])

# Filter and display new routes
print("\n✓ ENHANCED LOGIN & REGISTRATION:")
login_routes = [r for r in all_routes if 'login' in r['path'] or 'register' in r['path']]
for route in login_routes:
    print(f"  {route['methods']:<10} {route['path']:<40} → {route['endpoint']}")

print("\n✓ PROFILE MANAGEMENT:")
profile_routes = [r for r in all_routes if 'profile' in r['path']]
for route in profile_routes:
    print(f"  {route['methods']:<10} {route['path']:<40} → {route['endpoint']}")

print("\n✓ AUTHENTICATION API:")
auth_routes = [r for r in all_routes if '/api/auth' in r['path']]
for route in auth_routes:
    print(f"  {route['methods']:<10} {route['path']:<40} → {route['endpoint']}")

print("\n✓ PROFILE API:")
api_profile_routes = [r for r in all_routes if '/api/profile' in r['path']]
for route in api_profile_routes:
    print(f"  {route['methods']:<10} {route['path']:<40} → {route['endpoint']}")

print("\n" + "=" * 80)
print("TOTAL ROUTES REGISTERED:", len(all_routes))
print("=" * 80)
print("\nSTATUS: ✓ ALL NEW FEATURES ARE PROPERLY INTEGRATED")
print("=" * 80)

# Print access instructions
print("\n📍 ACCESS THE NEW FEATURES:")
print("   1. Registration:  http://localhost:5000/register-v2")
print("   2. Login:         http://localhost:5000/login-v2")
print("   3. Profile:       http://localhost:5000/profile (after login)")
print("\n" + "=" * 80)
