# 🔧 Complete Troubleshooting Guide

## ✅ **SOLUTION: Use the Fixed Startup Script**

### **Step 1: Use the Fixed Batch File**
```bash
# Double-click this file:
start_server_fixed.bat
```

### **Step 2: Manual Startup (If Batch File Doesn't Work)**
```bash
# Open Command Prompt and run:
cd "C:\Users\vidya\Documents\medicine tracker"
node index.js
```

## 🚨 **Common "Failed to Fetch" Errors & Solutions:**

### **Error 1: "Failed to fetch" on all pages except login**
**Cause:** Server not running or API endpoints not working
**Solution:**
```bash
# Stop all servers
taskkill /F /IM node.exe
taskkill /F /IM python.exe

# Start only Node.js server
cd "C:\Users\vidya\Documents\medicine tracker"
node index.js
```

### **Error 2: "Cannot GET /api/..." errors**
**Cause:** Wrong server running (Python instead of Node.js)
**Solution:**
```bash
# Stop Python server
taskkill /F /IM python.exe

# Start Node.js server
node index.js
```

### **Error 3: "Port 8000 already in use"**
**Cause:** Multiple servers running on same port
**Solution:**
```bash
# Stop all processes
taskkill /F /IM node.exe
taskkill /F /IM python.exe

# Wait 5 seconds, then start Node.js
timeout /t 5
node index.js
```

### **Error 4: "JSON file corrupted"**
**Cause:** JSON syntax errors in files
**Solution:**
```bash
# Server automatically fixes JSON files
# Just restart the server - it will recover automatically
node index.js
```

### **Error 5: "Cannot find module"**
**Cause:** Running from wrong directory
**Solution:**
```bash
# Make sure you're in the correct directory
cd "C:\Users\vidya\Documents\medicine tracker"
node index.js
```

## 🔍 **Diagnostic Steps:**

### **Step 1: Check if Server is Running**
```bash
# Test if server responds
curl http://localhost:8000/api/login-data
# Or in browser: http://localhost:8000/api/json-health
```

### **Step 2: Check JSON Files**
```bash
# Verify JSON files exist and are valid
node -e "console.log('Testing JSON files...'); try { require('./login_data.json'); console.log('✅ login_data.json OK'); } catch(e) { console.log('❌ login_data.json ERROR:', e.message); }"
```

### **Step 3: Check API Endpoints**
```bash
# Test each API endpoint
curl http://localhost:8000/api/login-data
curl http://localhost:8000/api/medicine-schedules?userId=1
curl http://localhost:8000/api/medicine-orders?userId=1
curl http://localhost:8000/api/medicine-kits?userId=1
```

## 🎯 **Complete Working Setup:**

### **1. Stop Everything First**
```bash
taskkill /F /IM node.exe
taskkill /F /IM python.exe
```

### **2. Start Node.js Server**
```bash
cd "C:\Users\vidya\Documents\medicine tracker"
node index.js
```

### **3. Verify Everything Works**
- Go to: http://localhost:8000/launcher.html
- Test login: http://localhost:8000/login.html
- Test APIs: http://localhost:8000/api/json-health

## 📊 **What Should Work After Fix:**

✅ **Login System** - User registration and login
✅ **Medicine Schedules** - Add, view, edit schedules
✅ **Medicine Orders** - Place and manage orders
✅ **Medicine Kits** - Request and manage kits
✅ **Medicine Search** - Check availability by city
✅ **User Profiles** - Individual user data
✅ **JSON Health** - Monitor all JSON files
✅ **Automatic Backups** - All files backed up
✅ **Error Recovery** - Automatic JSON repair

## 🚀 **Quick Fix Commands:**

```bash
# Complete reset and start
taskkill /F /IM node.exe
taskkill /F /IM python.exe
cd "C:\Users\vidya\Documents\medicine tracker"
node index.js
```

## 🎉 **Expected Result:**

When you run `node index.js`, you should see:
```
Server running on port 8000
✅ Successfully read JSON from [file paths]
```

Then all pages work:
- http://localhost:8000/launcher.html ✅
- http://localhost:8000/login.html ✅
- http://localhost:8000/default.html ✅
- http://localhost:8000/order.html ✅
- http://localhost:8000/kit.html ✅
- All APIs work ✅

**Use ONLY `node index.js` - Don't use Python server!**
