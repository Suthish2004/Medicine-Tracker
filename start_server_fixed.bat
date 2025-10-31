@echo off
echo ========================================
echo  Medicine Tracker Server Startup
echo ========================================
echo.

echo [1/5] Stopping any existing servers...
taskkill /F /IM node.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1
echo ✅ Existing servers stopped

echo.
echo [2/5] Checking JSON files...
if not exist "login_data.json" (
    echo {"users":[],"nextId":1} > login_data.json
    echo ✅ Created login_data.json
)

if not exist "medicine_availability.json" (
    echo {"cities":[],"medicines":[]} > medicine_availability.json
    echo ✅ Created medicine_availability.json
)

if not exist "medicine_schedules.json" (
    echo {"users":{},"globalNextId":1,"frequencyOptions":["Daily","Twice Daily","Three Times Daily","Weekly","Monthly","As Needed"],"commonMedicines":["Paracetamol","Amoxicillin","Metformin","Aspirin","Ibuprofen","Omeprazole","Atorvastatin","Lisinopril"]} > medicine_schedules.json
    echo ✅ Created medicine_schedules.json
)

if not exist "medicine_orders.json" (
    echo {"users":{},"globalNextOrderNumber":1,"orderStatuses":["pending","confirmed","processing","shipped","delivered","cancelled"],"paymentStatuses":["pending","paid","failed","refunded"],"deliveryTimeSlots":["Morning (9 AM - 12 PM)","Afternoon (12 PM - 5 PM)","Evening (5 PM - 8 PM)","Any Time"]} > medicine_orders.json
    echo ✅ Created medicine_orders.json
)

if not exist "medicine_kits.json" (
    echo {"users":{},"globalNextId":1,"kitTypes":[{"value":"firstAid","name":"First Aid Kit","description":"Basic medical supplies for minor injuries","price":299},{"value":"fever","name":"Fever Kit","description":"Medicines and supplies for fever management","price":199},{"value":"covid","name":"COVID Protection Kit","description":"Masks, sanitizers, and protective equipment","price":399},{"value":"cough","name":"Cough & Cold Kit","description":"Medicines for respiratory symptoms","price":249},{"value":"infection","name":"Infection Prevention Kit","description":"Antiseptics and wound care supplies","price":349},{"value":"custom","name":"Custom Bundle","description":"Personalized medical kit","price":0},{"value":"diabetes","name":"Diabetes Care Kit","description":"Supplies for diabetes management","price":499},{"value":"travel","name":"Travel Medical Kit","description":"Compact kit for travel emergencies","price":199},{"value":"other","name":"Other","description":"Custom medical requirements","price":0}],"kitStatuses":["requested","confirmed","preparing","ready","shipped","delivered","cancelled"]} > medicine_kits.json
    echo ✅ Created medicine_kits.json
)

echo.
echo [3/5] Creating backup directory...
if not exist "backups" mkdir backups
echo ✅ Backup directory ready

echo.
echo [4/5] Starting Node.js server...
echo 🚀 Server starting on http://localhost:8000
echo.
echo 📋 Available pages:
echo    - http://localhost:8000/launcher.html (Main Dashboard)
echo    - http://localhost:8000/login.html (User Login)
echo    - http://localhost:8000/default.html (Add Schedule)
echo    - http://localhost:8000/order.html (Place Order)
echo    - http://localhost:8000/kit.html (Request Kit)
echo    - http://localhost:8000/medicine.html (Medicine Search)
echo.
echo 🔧 API Health Check: http://localhost:8000/api/json-health
echo.
echo ⚠️  Press Ctrl+C to stop the server
echo ========================================
echo.

cd /d "C:\Users\vidya\Documents\medicine tracker"
node index.js

echo.
echo Server stopped. Press any key to exit...
pause >nul
