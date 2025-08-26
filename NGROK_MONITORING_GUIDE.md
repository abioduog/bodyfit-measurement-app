# BodyFit Ngrok Monitoring & Analytics Guide 📊

## 🎯 **Current Live Monitoring**

**📊 Ngrok Dashboard**: http://localhost:4040  
**🔗 Active Tunnel**: https://b2f7a1486fdb.ngrok-free.app  
**⏰ Session Started**: Aug 26, 2025 at 22:59 WAT  

---

## 🔍 **Real-Time Monitoring Dashboard**

### **Accessing the Dashboard**
```bash
# Open in browser
open http://localhost:4040

# Or visit manually
http://localhost:4040
```

### **Dashboard Overview**
The ngrok dashboard shows:
- **Active Tunnels**: All running tunnel URLs
- **Request History**: Every HTTP request in real-time
- **Response Details**: Status codes, headers, timing
- **Traffic Stats**: Bandwidth usage and request counts

---

## 📈 **Key Metrics to Monitor**

### **1. Request Volume**
- **Total Requests**: Overall usage indicator
- **Requests/Minute**: Peak usage times
- **Success Rate**: % of 200 OK responses
- **Error Rate**: % of 4XX/5XX errors

### **2. Response Times**
- **Average Response Time**: Overall performance
- **95th Percentile**: Worst-case performance
- **Slow Requests**: > 2 second response times
- **Failed Requests**: Timeouts and errors

### **3. User Behavior**
- **Device Types**: Mobile vs Desktop usage
- **Browser Types**: Chrome, Safari, Firefox breakdown
- **Geographic Distribution**: User locations (if available)
- **Feature Usage**: Which endpoints are most used

### **4. Nigerian Market Metrics**
- **Phone Validation**: +234 number usage rates
- **Network Performance**: MTN vs Airtel vs Glo speed
- **Payment Flow**: Conversion rates by tier (₦8 vs ₦25)
- **Camera Usage**: Success rates on different devices

---

## 🚨 **Alert Thresholds**

### **Performance Alerts**
```bash
# Set up monitoring alerts (conceptual)
Response Time > 5 seconds: ⚠️ WARNING
Response Time > 10 seconds: 🚨 CRITICAL
Error Rate > 10%: ⚠️ WARNING  
Error Rate > 25%: 🚨 CRITICAL
```

### **Usage Alerts**
```bash
# Free account limits (ngrok)
Requests > 40,000/month: ⚠️ Approaching limit
Bandwidth > 1GB/month: ⚠️ Approaching limit
Session > 2 hours: ⚠️ Will expire soon
```

---

## 📊 **Using the Ngrok Dashboard**

### **Request Inspector**
1. **Click any request** in the history
2. **View full details**:
   - Request headers and body
   - Response headers and body  
   - Timing breakdown
   - Error details (if any)

### **Replay Requests**
```bash
# Useful for debugging
1. Find problematic request in dashboard
2. Click "Replay" button  
3. Modify headers/body if needed
4. Send request again
```

### **Filter Requests**
```bash
# Dashboard filtering options
- By status code (200, 404, 500, etc.)
- By method (GET, POST, PUT, DELETE)
- By path (/api/sessions, /upload, etc.)
- By time range (last hour, day, etc.)
```

---

## 📱 **Mobile Testing Analytics**

### **Device Detection**
Monitor these User-Agent patterns:

```bash
# iPhone patterns
Mozilla/5.0 (iPhone; CPU iPhone OS

# Android patterns  
Mozilla/5.0 (Linux; Android

# iPad patterns
Mozilla/5.0 (iPad; CPU OS

# Desktop patterns
Mozilla/5.0 (Macintosh; Intel Mac OS X
Mozilla/5.0 (Windows NT
```

### **Camera API Usage**
Track these endpoints for camera functionality:

```bash
# Photo upload endpoints
POST /api/v1/sessions/{id}/upload
PUT /api/v1/sessions/{id}/photos

# Processing endpoints
POST /api/v1/sessions/{id}/process
GET /api/v1/sessions/{id}/status
```

---

## 🇳🇬 **Nigerian Market Analytics**

### **Phone Number Analysis**
Monitor validation patterns:

```bash
# Successful validations (200 responses)
+234801... (MTN) - Track success rate
+234701... (Airtel) - Track success rate  
+234901... (Glo) - Track success rate
+234911... (9mobile) - Track success rate

# Failed validations (400 responses)
08... (missing +234) - Common error
+1... (wrong country) - User confusion
```

### **Network Performance by Carrier**
Use request timing to analyze:

```bash
# Compare by IP ranges (rough estimates)
MTN: Faster uploads in Lagos/Abuja
Airtel: Consistent across regions
Glo: Variable performance  
9mobile: Limited coverage areas
```

---

## 🔧 **Advanced Monitoring Commands**

### **Quick Status Checks**
```bash
# Get current tunnel info
curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'

# Check tunnel health
curl -I $(curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url')

# Monitor request count
curl -s http://localhost:4040/api/requests | jq '.requests | length'
```

### **Export Request Data**
```bash
# Get request history (JSON)
curl -s http://localhost:4040/api/requests > requests_$(date +%Y%m%d).json

# Parse specific errors
curl -s http://localhost:4040/api/requests | jq '.requests[] | select(.response.status >= 400)'

# Get timing data
curl -s http://localhost:4040/api/requests | jq '.requests[] | {uri: .uri, duration: .duration}'
```

---

## 📊 **Performance Optimization**

### **Identify Bottlenecks**
1. **Slow Endpoints**: Sort requests by duration
2. **Large Uploads**: Monitor file upload times
3. **Database Queries**: Check backend API response times
4. **Network Issues**: Compare timing by user location

### **Common Issues & Solutions**

#### **Slow Photo Uploads**
```bash
# Signs in monitoring
- POST /upload requests > 30 seconds
- High failure rate on mobile networks
- Timeout errors (408, 504)

# Solutions  
- Compress images before upload
- Add retry logic with exponential backoff
- Implement upload progress indicators
```

#### **CORS Errors**
```bash
# Signs in monitoring  
- OPTIONS requests failing (preflight)
- 403/404 on API endpoints
- Browser console errors in traffic

# Solutions
- Update CORS_ORIGINS in backend/.env
- Add ngrok URL to allowed origins
- Check request headers for proper origin
```

#### **Camera Permission Issues**
```bash
# Signs in monitoring
- Requests stop after camera permission prompt
- No photo upload attempts after consent
- High bounce rate on capture page

# Solutions
- Improve permission request UX
- Add fallback for file input upload  
- Provide clear instructions for enabling camera
```

---

## 📝 **Testing Session Reports**

### **Daily Testing Summary Template**
```
Date: [YYYY-MM-DD]
Tunnel URL: [ngrok URL]
Testing Duration: [hours:minutes]

Metrics:
- Total Requests: [count]
- Unique Users: [estimate from IPs] 
- Success Rate: [%]
- Average Response Time: [ms]
- Mobile vs Desktop: [ratio]

Key Findings:
- [Top issue discovered]
- [Performance bottleneck]  
- [User experience insight]

Action Items:
- [ ] Fix [specific issue]
- [ ] Optimize [slow endpoint]
- [ ] Test [specific scenario]
```

### **Weekly Trend Analysis**
```bash
# Analyze patterns over multiple sessions
- Peak usage hours (Nigerian timezone)
- Most problematic endpoints
- Device-specific issues
- Network carrier performance differences
```

---

## 🔍 **Troubleshooting Guide**

### **Dashboard Not Loading**
```bash
# Check if ngrok is running
ps aux | grep ngrok

# Verify dashboard port
curl -I http://localhost:4040

# Restart if needed
pkill ngrok
ngrok http 4156
```

### **Missing Request Data**
```bash
# Dashboard shows no requests despite traffic
1. Verify tunnel is active
2. Check if requests are hitting tunnel URL
3. Clear dashboard cache (refresh browser)
4. Restart ngrok if needed
```

### **High Error Rates**
```bash
# Investigation steps
1. Filter by error status codes (4XX, 5XX)
2. Check common error patterns
3. Verify backend services are running
4. Test locally to isolate ngrok issues
```

---

## 🎯 **Success Metrics**

### **Testing Session Success Criteria**
- **📊 >90% Success Rate**: Most requests complete successfully
- **⚡ <3s Response Time**: Good user experience maintained  
- **📱 Mobile Compatibility**: Camera works on iOS/Android
- **🇳🇬 Nigerian Features**: Phone validation 100% accurate
- **🔄 No Critical Errors**: No blocking issues discovered

### **Production Readiness Indicators**
- **Load Handling**: Can handle expected concurrent users
- **Error Recovery**: Graceful handling of network issues
- **Cross-Platform**: Works across all target devices/browsers
- **Nigerian Networks**: Performs well on MTN, Airtel, Glo, 9mobile

---

## 🆘 **Getting Help**

### **When to Escalate Issues**
- **High error rates** (>25%) that persist
- **Complete service failures** affecting all users
- **Security concerns** from monitoring data
- **Performance degradation** across all networks

### **Support Information to Include**
1. **Tunnel URL**: Current ngrok URL being tested
2. **Time Range**: When issues occurred (in WAT)
3. **Error Patterns**: Specific status codes and endpoints
4. **Screenshots**: Dashboard screenshots showing issues
5. **Request Examples**: Sample failing requests from dashboard

---

**📊 Happy Monitoring!** Use these insights to optimize BodyFit for the Nigerian market and ensure excellent user experience across all devices and networks.