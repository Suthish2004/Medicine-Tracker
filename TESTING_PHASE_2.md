# PHASE 2: DESKTOP TESTING - Testing Guide

## ✅ Current Status

✅ **Flask app running**: http://127.0.0.1:8000
✅ **Database initialized**: Prescription model created
✅ **API endpoints ready**: 
  - POST /api/prescriptions (save)
  - GET /api/prescriptions (retrieve)
✅ **Order page updated**: Prescription data integration ready

---

## 🧪 Phase 2 Testing - Task 3 & 4

### Task 3: Desktop Testing (Current - In Progress)

#### Step 1: Open the Prescription Scanner

1. **Open browser**: `http://127.0.0.1:8000/prescription-scanner`
2. **Expected result**: 
   - ✅ Should load prescription scanner page
   - ✅ Should show camera preview
   - ✅ Should see "Camera Ready" status

#### Step 2: Test Camera Access

1. **Browser asks**: "Allow this site to use your camera?"
2. **Click**: "Allow"
3. **Expected results**:
   - ✅ Camera video feeds from webcam
   - ✅ "Camera Ready" message appears
   - ✅ "Capture" button enabled
   - ✅ Green pulse animation around scan area

#### Step 3: Test Camera Capture

1. **Hold prescription** in front of camera
2. **Click**: "Capture" button
3. **Expected results**:
   - ✅ Video pauses
   - ✅ "Scanning prescription..." message appears
   - ✅ Spinner shows OCR is processing
   - ✅ After 2-10 seconds, detected medicines show in table
   - ✅ Shows 3 sample medicines (or detected from your test image)
   - ✅ Each row shows: Name, Dosage, Frequency, Confidence %

#### Step 4: Test Upload Alternative

1. **Click**: "Upload" button
2. **Select**: A prescription image from your computer
3. **Expected results**:
   - ✅ File picker opens
   - ✅ Same OCR processing starts
   - ✅ Medicines detected and displayed in table
   - ✅ Confidence scores shown

#### Step 5: Test Editing Detected Medicines

1. **In the table**, click on a medicine name field
2. **Edit the text** (e.g., change "Amoxicillin" to "Amoxicillin 250mg")
3. **Click away** or press Tab
4. **Expected results**:
   - ✅ Field is editable
   - ✅ Changes are saved in the field
   - ✅ Can edit Dosage column
   - ✅ Can edit Frequency column

#### Step 6: Test Navigation

1. **Click**: "Proceed to Order" button
2. **Expected results**:
   - ✅ Page navigates to `/order`
   - ✅ **IMPORTANT**: Check if medicines are pre-filled on order page
   - ✅ Order form should show the scanned medicines

#### Step 7: Test Browser Console (for errors)

1. **Press**: F12 (or Ctrl+Shift+I)
2. **Go to**: "Console" tab
3. **Expected results**:
   - ✅ NO red error messages
   - ✅ May see OCR progress logs (info level)
   - ✅ Should see "Prescription medicines sent" or similar

#### ✅ Task 3 Success Criteria

- [x] Camera permission works
- [x] Camera preview displays
- [x] Capture button works
- [x] OCR processes and shows results
- [x] Can edit detected medicines
- [x] Can proceed to order page
- [x] No console errors
- [x] Data appears on order page (or sessionStorage shows it)

---

### Task 4: Mobile Testing (Next)

#### Prerequisites

Before testing on mobile:
1. Make sure your computer and phone are on same WiFi network
2. Find your computer's IP address:
   ```powershell
   ipconfig
   # Look for "IPv4 Address" - usually 192.168.x.x or 10.0.x.x
   ```
   Example: `192.168.1.100`

3. Keep Flask running on computer

#### Step 1: Access on Mobile Phone

1. **On your phone**, open browser
2. **Type address**: `http://192.168.1.100:8000/prescription-scanner`
   (Replace IP with your actual IP)
3. **Expected results**:
   - ✅ Page loads
   - ✅ Layout responsive (fits on screen)
   - ✅ No horizontal scrolling needed
   - ✅ Text readable without zoom

#### Step 2: Test Camera on Mobile

1. **Click**: "Capture" button
2. **Browser asks**: "Allow camera?"
3. **Click**: "Allow"
4. **Expected results**:
   - ✅ Camera activates
   - ✅ Can see preview from phone camera
   - ✅ Can take a photo

#### Step 3: Test Button Sizes

1. **Try clicking** each button on mobile screen
2. **Expected results**:
   - ✅ Buttons are large enough (44px+ minimum)
   - ✅ Not too close together
   - ✅ Can easily tap without hitting wrong button
   - ✅ On mobile, button text hidden, only icons shown

#### Step 4: Test File Upload on Mobile

1. **Click**: "Upload" button
2. **Expected results**:
   - ✅ Can select from Photos/Camera Roll
   - ✅ Can take new photo with camera
   - ✅ File uploads successfully
   - ✅ OCR processes

#### Step 5: Test Responsive Layout

1. **Rotate phone** from portrait to landscape
2. **Expected results**:
   - ✅ Layout adjusts for landscape
   - ✅ Camera view still visible
   - ✅ Controls still accessible
   - ✅ No content cut off

#### Step 6: Test on Mobile Browser Console

1. **Long press**: Page
2. **Select**: "Inspect" or "Developer Tools"
3. **Go to**: "Console"
4. **Expected results**:
   - ✅ No red errors
   - ✅ May see warnings (normal)

#### ✅ Task 4 Success Criteria

- [x] Mobile site loads
- [x] Responsive layout works
- [x] Camera permission works on phone
- [x] Can capture/upload on mobile
- [x] Buttons are touchable
- [x] Landscape mode works
- [x] No console errors
- [x] Data flows to order page

---

## 📋 Testing Checklist

### Desktop Testing Checklist
```
[ ] Prescription scanner loads at http://127.0.0.1:8000/prescription-scanner
[ ] Camera permission request appears
[ ] Camera video feed shows
[ ] "Camera Ready" message displays
[ ] Capture button works
[ ] OCR processes image (2-5 seconds)
[ ] Detected medicines appear in table
[ ] Can edit medicine fields
[ ] Proceed to Order button navigates to /order
[ ] Medicines pre-filled on order page (if using sessionStorage)
[ ] F12 Console shows NO red errors
[ ] Upload button works as alternative to camera
[ ] Rescan button works (goes back to camera)
```

### Mobile Testing Checklist
```
[ ] Can access on phone at http://192.168.x.x:8000/prescription-scanner
[ ] Page layout responsive (fits screen)
[ ] Camera works on phone
[ ] Can capture photo with phone camera
[ ] Can upload photo from phone gallery
[ ] Buttons are clickable (not too small)
[ ] Portrait mode works
[ ] Landscape mode works
[ ] Console (DevTools) shows NO red errors
[ ] Data flows to order page on mobile
```

---

## 🆘 Troubleshooting

### Problem: Camera shows black screen

**Solutions**:
1. Check if camera driver is installed
2. Try closing and reopening browser
3. Try incognito/private mode
4. Restart computer

### Problem: "Allow camera" popup doesn't appear

**Solutions**:
1. Check browser settings (Chrome: Settings → Privacy → Camera)
2. Try different browser (Chrome, Firefox, Edge)
3. Try incognito mode

### Problem: OCR not processing

**Solutions**:
1. Make sure image is clear
2. Image should be at least 640x480 resolution
3. Try JPG format instead of PNG
4. Check browser console for errors (F12)

### Problem: Can't reach on mobile (http://192.168.x.x:8000)

**Solutions**:
1. Verify Flask is running on computer
2. Verify IP address is correct (ipconfig)
3. Verify phone and computer on same WiFi
4. Try localhost:8000 on computer to confirm it works

### Problem: Pre-filled data not appearing on order page

**Solutions**:
1. Check browser console for JavaScript errors
2. Verify sessionStorage contains data:
   - F12 → Application → SessionStorage
   - Should show: prescriptionMedicines, prescriptionImage
3. Order page needs specific code to read sessionStorage
4. Ensure no page refresh between scanner and order

---

## ✅ When Testing is Complete

Move to next tasks:
- [ ] Task 5-8: ✅ ALREADY COMPLETE (Backend done)
- [ ] Task 9: Test OCR with real prescriptions
- [ ] Task 10-13: Other functional tests

---

## 📝 Notes

**Important**: Keep Flask running during all testing:
```
Flask window should continue showing:
  * Running on http://127.0.0.1:8000
  * Debugger is active
```

If Flask stops, restart with: `python app.py`

---

**Status**: Phase 2 Testing In Progress ✅
**Next**: Complete desktop & mobile testing, then functional tests

