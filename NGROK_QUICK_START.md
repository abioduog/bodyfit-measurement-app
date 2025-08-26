# BodyFit Ngrok Quick Start Guide 🚀

## 🔗 **LIVE TESTING NOW**

**Current Active URL**: https://b2f7a1486fdb.ngrok-free.app  
**Status**: ✅ Live and ready for testing  
**Share with testers**: Copy the URL above  

---

## ⚡ **For Testers (Non-Technical)**

### **Step 1**: Click the Link
👆 **Just click**: https://b2f7a1486fdb.ngrok-free.app

### **Step 2**: Bypass Warning (if shown)
If you see an ngrok warning page:
1. Click **"Visit Site"** 
2. The BodyFit app will load immediately

### **Step 3**: Start Testing
- 📱 **Mobile**: Test camera features (most important!)
- 💻 **Desktop**: Test full workflow
- 📞 **Phone Numbers**: Use +234 format (Nigerian)
- 💰 **Pricing**: Check Naira (₦) displays correctly

---

## 🛠️ **For Developers**

### **Check Current Tunnel Status**
```bash
# Quick status check
curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'

# Full tunnel information
curl -s http://localhost:4040/api/tunnels | jq '.'
```

### **Start New Tunnel (if needed)**
```bash
# Simple frontend tunnel
ngrok http 4156

# With custom subdomain (paid account)
ngrok http 4156 --subdomain=bodyfit-test

# With basic auth
ngrok http 4156 --auth "user:pass"
```

### **Monitor Live Traffic**
- **Dashboard**: http://localhost:4040
- **Real-time requests**: See all API calls and responses
- **Performance**: Response times and error tracking

---

## 📋 **Copy-Paste Commands**

### **For Project Owner**
```bash
# Check if services are running
curl -I http://localhost:4156 && curl -I http://localhost:9156

# Start BodyFit if needed
./start-bodyfit.sh

# Start simple tunnel
ngrok http 4156

# Get the public URL
curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'
```

### **Update CORS for New Tunnel**
```bash
# If you get a new tunnel URL, update the backend
echo "CORS_ORIGINS=http://localhost:4156,http://localhost:8247,https://bodyfit.ng,https://YOUR_NEW_NGROK_URL.ngrok-free.app" >> backend/.env

# Restart backend
pkill -f "uvicorn" && cd backend && uvicorn main:app --reload --port 9156 &
```

---

## 🔍 **Troubleshooting Quick Fixes**

### **Tunnel Not Working**
```bash
# Check if ngrok is authenticated
ngrok authtoken --log=stdout

# Kill existing ngrok processes
pkill ngrok

# Start fresh
ngrok http 4156
```

### **Authentication Error**
```bash
# Get your token from: https://dashboard.ngrok.com/get-started/your-authtoken
ngrok authtoken YOUR_TOKEN_HERE
```

### **Services Not Running**
```bash
# Check ports
lsof -i :4156 && lsof -i :9156

# Start BodyFit
./start-bodyfit.sh

# Wait 10 seconds, then start tunnel
sleep 10 && ngrok http 4156
```

---

## 🇳🇬 **Nigerian Testing Checklist**

### **Phone Numbers**
- ✅ +2348012345678 (MTN)
- ✅ +2347012345678 (Airtel)  
- ✅ +2349012345678 (Glo)
- ✅ +2349112345678 (9mobile)

### **Currency Display**
- ✅ Free mode: ₦0
- ✅ Standard mode: ₦8
- ✅ Premium mode: ₦25

### **Camera Testing**
- ✅ Front camera (selfie mode)
- ✅ Back camera (main camera)
- ✅ Photo upload works
- ✅ Multiple photos in sequence

### **WhatsApp Integration**
- ✅ Share measurement link
- ✅ Business messaging format
- ✅ Nigerian phone format in WhatsApp

---

## 🚨 **Free Account Limits**

| Limitation | Impact | Solution |
|------------|---------|----------|
| **1 Tunnel Only** | Can't run frontend + backend tunnels simultaneously | ✅ Frontend tunnel proxies to backend |
| **2 Hour Sessions** | Tunnel expires after 2 hours | 🔄 Restart with `ngrok http 4156` |
| **Bandwidth Limits** | May throttle heavy usage | ⚡ Test efficiently, avoid large uploads |

---

## 📱 **Device Testing Matrix**

### **Mobile Devices**
- 📱 **Android**: Chrome, Samsung Browser, Firefox
- 📱 **iOS**: Safari, Chrome
- 📱 **Camera**: Test on both front/back cameras
- 📱 **Network**: WiFi vs Mobile data

### **Desktop/Laptop**
- 💻 **Chrome**: Primary testing browser
- 💻 **Safari**: macOS testing
- 💻 **Firefox**: Secondary browser
- 💻 **Edge**: Windows compatibility

---

## ⭐ **Success Metrics**

### **Core Functionality**
- [ ] App loads without errors
- [ ] Camera access granted
- [ ] 4 photos captured successfully  
- [ ] Processing completes
- [ ] Measurements display properly
- [ ] Export/share works

### **Nigerian Features**
- [ ] Phone validation works for +234 numbers
- [ ] Naira currency displays correctly
- [ ] WhatsApp sharing generates proper links
- [ ] NDPR consent flow completes
- [ ] All network types work (MTN, Airtel, etc.)

---

## 🆘 **Get Help**

### **Quick Support Commands**
```bash
# Check everything is working
curl https://b2f7a1486fdb.ngrok-free.app

# View ngrok dashboard  
open http://localhost:4040

# Check local services
open http://localhost:4156
open http://localhost:9156/docs
```

### **Report Issues**
When reporting problems, include:
1. **Device**: iPhone 12, Chrome on Android, etc.
2. **Network**: WiFi vs mobile data, location
3. **Error**: Screenshot or error message
4. **Steps**: What you were trying to do
5. **URL**: Which ngrok URL you're testing

---

**🎉 Happy Testing!** The tunnel is live and ready for comprehensive testing across all devices and networks.