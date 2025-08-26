# BodyFit Tester Handbook 📱

## 🚀 **QUICK START - Just Click and Test**

**Test URL**: https://b2f7a1486fdb.ngrok-free.app  
**What to do**: Click the link above, then follow the steps below  

---

## 👋 **For Non-Technical Testers**

### **Step 1**: Access the App
1. Click this link: **https://b2f7a1486fdb.ngrok-free.app**
2. If you see a warning page, click **"Visit Site"**
3. The BodyFit app will load

### **Step 2**: Basic Navigation Test
- ✅ App loads completely (no blank screens)
- ✅ You can see the BodyFit logo and interface
- ✅ Buttons and text are readable
- ✅ No error messages appear

### **Step 3**: Test Client Flow
1. **Click "Get Started as Client"** or similar button
2. **Fill in your details**:
   - Name: Use your real name
   - Phone: Use format +234XXXXXXXXX (e.g., +2348012345678)
   - Email: Your real email (optional)
   - Location: Any Nigerian city
   - Height: Your height in cm
   - Garment: Choose any type

3. **Consent Process**:
   - ✅ Data consent form appears
   - ✅ You can read the terms
   - ✅ "Accept" button works

4. **Calibration Sheet**:
   - ✅ Download button works
   - ✅ PDF file downloads to your device
   - ✅ PDF contains measurement squares

### **Step 4**: Camera Testing *(Most Important)*
This is where most issues occur, so test carefully:

1. **Camera Permission**:
   - Browser asks for camera permission
   - ✅ Click "Allow" when prompted
   - ✅ Camera view appears

2. **Photo Capture**:
   - ✅ Take "Front" photo (facing camera)
   - ✅ Take "Side" photo (profile view)  
   - ✅ Take "Back" photo (back to camera)
   - ✅ Take "Arm Relaxed" photo (arms at sides)

3. **Upload Process**:
   - ✅ Each photo uploads successfully
   - ✅ No error messages during upload
   - ✅ Progress indicators work
   - ✅ Can move to next photo

### **Step 5**: Processing & Results
1. **Processing Phase**:
   - ✅ Processing starts automatically
   - ✅ Progress bar shows movement
   - ✅ Takes reasonable time (under 2 minutes)

2. **Results Display**:
   - ✅ Measurements appear in a table
   - ✅ All measurements show numbers (not "N/A")
   - ✅ Measurements are in centimeters (cm)
   - ✅ Export options work

---

## 📱 **Device-Specific Testing**

### **Mobile Phones (iPhone/Android)**
**Priority**: 🔥 HIGH - Most users will use mobile

#### **Camera Tests**:
- [ ] **Front camera** (selfie camera) works
- [ ] **Back camera** (main camera) works  
- [ ] Can **switch between cameras** during capture
- [ ] Photos are **clear and not blurry**
- [ ] **Flash works** (if needed for lighting)

#### **Touch Interface**:
- [ ] All buttons are **easy to tap**
- [ ] **Scrolling works** smoothly
- [ ] **Zoom gestures** work (pinch to zoom)
- [ ] **Text input** works (on-screen keyboard)

#### **Common Issues to Watch For**:
- ❌ Camera permission denied
- ❌ Photos appear sideways/rotated
- ❌ Upload takes too long or fails
- ❌ Buttons too small to tap
- ❌ Text too small to read

### **Desktop/Laptop**
**Priority**: 🟡 MEDIUM - Some users prefer larger screens

#### **Webcam Tests**:
- [ ] **Webcam permission** granted
- [ ] **Photo quality** is acceptable
- [ ] **Lighting detection** works
- [ ] **Full body** fits in frame

#### **Browser Tests**:
- [ ] **Chrome**: Works perfectly
- [ ] **Safari**: Works on macOS
- [ ] **Firefox**: Secondary browser
- [ ] **Edge**: Windows compatibility

---

## 🇳🇬 **Nigerian Market Testing**

### **Phone Number Validation**
Test these Nigerian phone formats:

#### **Should Work** ✅:
- [ ] +2348012345678 (MTN)
- [ ] +2347012345678 (Airtel)
- [ ] +2349012345678 (Glo)
- [ ] +2349112345678 (9mobile)

#### **Should Show Errors** ❌:
- [ ] 08012345678 (missing country code)
- [ ] +1234567890 (wrong country)
- [ ] +234801234567 (too short)

### **Currency Display**
Check that pricing shows in Nigerian Naira:

- [ ] **Free Mode**: Shows ₦0 (not $0)
- [ ] **Standard Mode**: Shows ₦8 (not $8)
- [ ] **Premium Mode**: Shows ₦25 (not $25)

### **WhatsApp Integration**
- [ ] **Share button** creates WhatsApp link
- [ ] **Message format** looks professional
- [ ] **Phone number** in +234 format
- [ ] **Link works** on WhatsApp

### **Network Testing**
Test on different Nigerian networks:

- [ ] **MTN**: Test upload speed and reliability
- [ ] **Airtel**: Check connection stability
- [ ] **Glo**: Verify upload functionality  
- [ ] **9mobile**: Test overall performance

---

## 🧪 **Specific Test Scenarios**

### **Scenario 1**: Happy Path (Everything Works)
1. Fill form with valid Nigerian phone (+234...)
2. Download calibration sheet successfully
3. Capture all 4 photos without errors
4. Processing completes in under 2 minutes
5. Results show all measurements
6. Export works (CSV/Excel download)

**Expected Result**: ✅ Complete success, no errors

### **Scenario 2**: Network Issues (Slow Connection)
1. Use slow mobile data or weak WiFi
2. Start the measurement process
3. Test photo uploads during poor connectivity

**Watch For**:
- ⏳ Reasonable loading times
- 🔄 Proper retry mechanisms  
- 📶 Network error messages
- 💾 Offline capability (if any)

### **Scenario 3**: Camera Problems
1. Test with poor lighting conditions
2. Try capturing from different angles
3. Test with camera permission denied initially

**Watch For**:
- 💡 Lighting guidance messages
- 📐 Posture correction prompts
- 🔒 Permission request handling
- 🎯 Photo quality validation

### **Scenario 4**: Invalid Data Entry
1. Try invalid phone numbers
2. Enter unrealistic height values
3. Leave required fields empty

**Expected Results**:
- ❌ Clear error messages
- ✏️ Field validation works
- 🔄 Can correct and retry
- 💡 Helpful guidance text

---

## 📊 **Bug Reporting Template**

When you find a problem, please report it using this format:

### **Bug Report**
```
Title: [Brief description of the issue]

Device: [iPhone 12, Samsung Galaxy S21, MacBook Pro, etc.]
Browser: [Chrome, Safari, Firefox, Edge + version]
Network: [WiFi, MTN 4G, Airtel 3G, etc.]
Location: [City, State in Nigeria]

Steps to Reproduce:
1. First step...
2. Second step...
3. Third step...

Expected Result:
[What should happen]

Actual Result:
[What actually happened]

Screenshots:
[Attach screenshots if possible]

Additional Notes:
[Any other relevant information]
```

### **Example Good Bug Report**
```
Title: Camera permission denied blocks photo capture

Device: iPhone 13, iOS 16.4
Browser: Safari 16.4
Network: MTN 4G in Lagos
Location: Victoria Island, Lagos

Steps to Reproduce:
1. Open https://b2f7a1486fdb.ngrok-free.app
2. Complete client info form
3. Click "Start Photo Capture"
4. Click "Deny" when Safari asks for camera permission
5. Try to capture front photo

Expected Result:
App should show message asking to enable camera permission with instructions

Actual Result:
App shows blank screen, no guidance on how to fix

Screenshots: [Attached blank_screen.png]

Additional Notes:
When I manually enabled camera in Safari settings and refreshed, it worked perfectly.
```

---

## ✅ **Testing Checklist**

### **Basic Functionality**
- [ ] App loads without errors
- [ ] All pages are accessible
- [ ] Forms accept valid input
- [ ] Navigation works smoothly

### **Camera & Photo Features**
- [ ] Camera permission requests work
- [ ] All 4 photo types can be captured
- [ ] Photos upload successfully
- [ ] Processing completes successfully

### **Nigerian Market Features**
- [ ] Phone validation works for +234 numbers
- [ ] Currency shows in Naira (₦)
- [ ] WhatsApp sharing works
- [ ] All networks (MTN, Airtel, etc.) work

### **User Experience**
- [ ] Text is readable on all devices
- [ ] Buttons are easy to tap/click
- [ ] Loading states are clear
- [ ] Error messages are helpful

### **Performance**
- [ ] App loads quickly (under 10 seconds)
- [ ] Photo uploads complete in reasonable time
- [ ] Processing doesn't timeout
- [ ] No crashes or freezes

---

## 🎯 **Success Criteria**

**Minimum Acceptable Performance**:
- ✅ **90% of testers** can complete basic flow
- ✅ **Camera works** on iPhone and Android
- ✅ **Upload succeeds** on MTN, Airtel, Glo networks
- ✅ **Nigerian phone validation** is 100% accurate
- ✅ **Currency displays** correctly in Naira

**Ideal Performance**:
- ✅ **95% success rate** across all devices
- ✅ **Under 30 seconds** total processing time
- ✅ **Works offline** for basic functionality
- ✅ **Perfect accessibility** on all screen sizes

---

## 📞 **Getting Help**

### **If You Get Stuck**
1. **Try refreshing** the page (most common fix)
2. **Check camera permissions** in browser settings
3. **Try different browser** (Chrome usually works best)
4. **Check network connection** (try WiFi vs mobile data)

### **Contact for Support**
- **Urgent Issues**: Report immediately with screenshots
- **General Feedback**: Can wait until testing session ends
- **Suggestions**: Always welcome for improvements

### **Common Fixes**
- **Blank screen**: Refresh page, check internet connection
- **Camera not working**: Check browser permissions
- **Upload failing**: Try smaller photos, check network
- **Measurements wrong**: Report with photo samples

---

**🎉 Thank you for testing BodyFit!** Your feedback helps make it better for the Nigerian fashion industry.