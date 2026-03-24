# 🚀 Quick Start Guide - New Features Testing

## Installation & Setup

### 1. Install Required Dependencies
```bash
pip install werkzeug
```

### 2. Database Migration
The new User model fields will be automatically created on first run. If you have an existing database:

```bash
# Delete old database (optional - loses existing data)
rm medicine_kit.db

# Or migrate manually by running:
# In your Python shell or app context:
from app import app, db
with app.app_context():
    db.create_all()
```

### 3. Create Upload Directory
```bash
mkdir -p static/uploads/avatars
chmod 755 static/uploads/avatars
```

---

## 🎯 Testing the New Features

### Test 1: Enhanced Registration
**URL:** http://localhost:5000/register-v2

**Test Case 1: Valid Registration**
```
Name: John Doe
Age: 30
Phone: +91 98765 43210
Email: john@example.com
Username: john_doe123
Password: SecurePass123
Blood Group: O+
Disease: Diabetes
Allergy: Penicillin
```

**Expected Result:**
- ✅ Form validates in real-time
- ✅ Password strength shows "Strong"
- ✅ Account created successfully
- ✅ Message: "Account created! Redirecting to email verification..."
- ✅ User data stored in database

**Test Case 2: Weak Password**
```
Password: pass
```

**Expected Result:**
- ✅ Password strength shows "Weak"
- ✅ Requirements show unmet conditions
- ✅ Submit button may be disabled or show error

**Test Case 3: Duplicate Email**
```
Email: john@example.com (already exists)
```

**Expected Result:**
- ✅ Error: "Email already exists"

**Test Case 4: Invalid Username**
```
Username: jo (too short)
Username: john@doe (invalid characters)
```

**Expected Result:**
- ✅ Error shown for each invalid username

---

### Test 2: Enhanced Login
**URL:** http://localhost:5000/login-v2

**Test Case 1: Login with Email**
```
Tab: "Password Login"
Identifier: john@example.com
Password: SecurePass123
Remember me: Checked
```

**Expected Result:**
- ✅ Login successful
- ✅ Redirected to /category
- ✅ Session created with user data
- ✅ Remember token generated

**Test Case 2: Login with Username**
```
Identifier: john_doe123
Password: SecurePass123
```

**Expected Result:**
- ✅ Login successful

**Test Case 3: Login with Phone**
```
Tab: "Phone Login"
Phone: +91 98765 43210
```

**Expected Result:**
- ✅ Login successful using only phone
- ✅ Auto-creates legacy user if new phone

**Test Case 4: Wrong Password**
```
Password: WrongPassword
```

**Expected Result:**
- ✅ Error: "Invalid credentials"
- ✅ No sensitive info leaked

**Test Case 5: Non-existent User**
```
Identifier: nonexistent@example.com
```

**Expected Result:**
- ✅ Error: "Invalid credentials" (generic for security)

**Test Case 6: Remember Me**
```
Remember me: Checked
```

**Expected Result:**
- ✅ Session persists for 30 days
- ✅ Closing and reopening browser keeps login
- ✅ Remember token stored in User model

---

### Test 3: Profile Management
**URL:** http://localhost:5000/profile (after login)

#### Tab 1: Profile
**Test Case 1: Update Profile**
```
Name: John Updated
Age: 35
```

**Expected Result:**
- ✅ Changes saved immediately
- ✅ Success message shown
- ✅ Changes persist on refresh

**Test Case 2: Upload Avatar**
```
Click "Change Avatar"
Select: profile_pic.jpg (5MB or less)
```

**Expected Result:**
- ✅ Image preview updated
- ✅ File saved to static/uploads/avatars/
- ✅ Avatar URL stored in database
- ✅ Success message shown

**Test Case 3: Avatar Size Limit**
```
Upload: large_image.jpg (> 5MB)
```

**Expected Result:**
- ✅ Error: "File size exceeds 5MB limit"

**Test Case 4: Invalid File Type**
```
Upload: document.pdf
```

**Expected Result:**
- ✅ Error: "Only jpg, jpeg, png, gif files are allowed"

---

#### Tab 2: Medical Info
**Test Case 1: Update Medical Information**
```
Blood Group: AB+
Disease: Hypertension, Cholesterol
Allergy: Aspirin
```

**Expected Result:**
- ✅ Information saved
- ✅ Persists on page reload
- ✅ Can be updated anytime

---

#### Tab 3: Security
**Test Case 1: Change Password**
```
Current Password: SecurePass123
New Password: NewSecurePass456
Confirm: NewSecurePass456
```

**Expected Result:**
- ✅ Password changed successfully
- ✅ Old password no longer works
- ✅ New password works for login

**Test Case 2: Password Mismatch**
```
New Password: NewSecurePass456
Confirm: DifferentPassword
```

**Expected Result:**
- ✅ Error: "Passwords do not match"

**Test Case 3: Wrong Current Password**
```
Current Password: WrongPassword
```

**Expected Result:**
- ✅ Error: "Current password is incorrect"

---

#### Tab 4: Account
**Test Case 1: View Account Status**
```
Expected to see:
- Account Created: [date]
- Last Login: [datetime]
- Email Verified: ✅ Yes / ❌ No
```

**Expected Result:**
- ✅ All information displayed correctly

**Test Case 2: Delete Account**
```
Click "Delete Account"
Confirm: Yes
Enter Password: SecurePass123
```

**Expected Result:**
- ✅ Account deleted
- ✅ Session cleared
- ✅ Redirected to login
- ✅ Cannot login with deleted credentials

**Test Case 3: Delete Account Declined**
```
Click "Delete Account"
Click Cancel in confirmation dialog
```

**Expected Result:**
- ✅ Account remains active
- ✅ No changes made

---

## 🔍 Database Verification

### Check User was Created
```python
# In Python console
from models import User
from app import app

with app.app_context():
    user = User.query.filter_by(username='john_doe123').first()
    print(user.to_dict())
    
    # Expected output:
    # {
    #     'id': 1,
    #     'phone': '+919876543210',
    #     'username': 'john_doe123',
    #     'email': 'john@example.com',
    #     'name': 'John Doe',
    #     'avatar_url': '/static/uploads/avatars/user_1_...',
    #     'email_verified': False,
    #     'blood_group': 'O+',
    #     'disease': 'Diabetes',
    #     'allergy': 'Penicillin',
    #     'age': 30,
    #     'created_at': '2026-03-23T10:30:00',
    #     'last_login': '2026-03-23T10:35:00'
    # }
```

### Verify Password Hash
```python
from auth_utils import AuthUtils

password = 'SecurePass123'
user_hash = user.password_hash

# Verify it's hashed (should start with pbkdf2:sha256)
print("Hash starts with:", user_hash[:20])

# Verify correct password
is_valid = AuthUtils.verify_password(user_hash, 'SecurePass123')
print("Correct password:", is_valid)  # Should be True

# Verify wrong password
is_valid = AuthUtils.verify_password(user_hash, 'WrongPassword')
print("Wrong password:", is_valid)  # Should be False
```

---

## 🐛 Troubleshooting

### Issue: "Cannot import auth_utils"
**Solution:**
```bash
# Make sure auth_utils.py is in the root directory
# and check imports in authroutes or app.py
```

### Issue: "Database error when saving password"
**Solution:**
```bash
# Check if password_hash column exists
# Run: db.create_all() in app context
from app import db, app
with app.app_context():
    db.create_all()
```

### Issue: "Avatar upload returns 500 error"
**Solution:**
```bash
# Create upload directory
mkdir -p static/uploads/avatars
chmod 755 static/uploads/avatars

# Check file permissions
ls -la static/uploads/
```

### Issue: "Email verification link not working"
**Solution:**
```
- Email service not yet implemented
- Manually verify using:
  
  from models import User
  user = User.query.get(user_id)
  user.email_verified = True
  user.email_verification_token = None
  db.session.commit()
```

### Issue: "Remember me not persisting"
**Solution:**
```python
# Check session configuration in app.py
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)

# Ensure cookies are enabled in browser
# Try in incognito/private mode
```

---

## 📊 API Testing (curl/Postman)

### Register (v2)
```bash
curl -X POST http://localhost:5000/api/auth/register-v2 \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+919876543210",
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123",
    "name": "Test User",
    "age": 25
  }'
```

### Login (v2)
```bash
curl -X POST http://localhost:5000/api/auth/login-v2 \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "testuser",
    "password": "TestPass123",
    "remember_me": true
  }'
```

### Get Profile
```bash
curl -X GET http://localhost:5000/api/profile/me \
  -H "Content-Type: application/json"
```

### Update Profile
```bash
curl -X PUT http://localhost:5000/api/profile/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Name",
    "age": 30,
    "blood_group": "O+"
  }'
```

### Change Password
```bash
curl -X PUT http://localhost:5000/api/profile/1/password \
  -H "Content-Type: application/json" \
  -d '{
    "old_password": "TestPass123",
    "new_password": "NewPass456",
    "confirm_password": "NewPass456"
  }'
```

---

## ✅ Testing Checklist

### Authentication
- [ ] Register with all fields
- [ ] Register with minimal required fields
- [ ] Login with email + password
- [ ] Login with username + password
- [ ] Login with phone + password
- [ ] Test remember me (30 days)
- [ ] Test logout
- [ ] Test session invalidation

### Profile
- [ ] View profile information
- [ ] Update name and age
- [ ] Add/update medical information
- [ ] Upload avatar (valid file)
- [ ] Upload avatar (invalid file)
- [ ] Upload avatar (too large)
- [ ] Change password

### Security
- [ ] Weak password rejection
- [ ] Duplicate email detection
- [ ] Duplicate username detection
- [ ] Password hashing in database
- [ ] Invalid credentials handling
- [ ] Account deletion

### Database
- [ ] User records created correctly
- [ ] Passwords stored as hashes
- [ ] Avatar URLs stored
- [ ] Medical info persisted
- [ ] Timestamps recorded

---

## 🎉 Success Indicators

All tests pass when you see:

✅ **Registration:**
- Form validates password strength in real-time
- All required fields validated
- User created in database with hashed password
- Can immediately login with new credentials

✅ **Login:**
- Works with email, username, or phone
- Remember me persists session for 30 days
- Login times recorded in `last_login`
- Session created with user info

✅ **Profile:**
- All fields save immediately
- Avatar uploads to file system
- Medical info retrievable
- Changes persist on page reload

✅ **Security:**
- Passwords cannot be viewed in database (hashed)
- Password change requires current password
- Account deletion permanently removes user
- Password reset flow works (when emails configured)

---

**Ready to test!** Start with `/register-v2` and `/login-v2` 🚀
