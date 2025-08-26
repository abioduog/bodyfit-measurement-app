# BodyFit Remote Testing Guide 🌍

## 🚀 **CURRENT TESTING STATUS**

**🔗 Active Tunnel**: https://b2f7a1486fdb.ngrok-free.app  
**📱 Status**: ✅ Live and accessible for testing  
**⏰ Started**: August 26, 2025 at 22:59 WAT  
**🔧 Services**: Frontend (4156) + Backend (9156)  

---

## Overview

This guide explains how to share your local BodyFit application with remote testers using secure ngrok tunnels. Perfect for getting feedback from users without giving them direct access to your development machine.

### 🔥 **Quick Access for Testers**
**Just click**: https://b2f7a1486fdb.ngrok-free.app  
*(Click "Visit Site" if you see an ngrok warning page)*

## Quick Start

```bash
# One-command sharing (recommended)
./share-bodyfit.sh

# Share for 30 minutes with password protection
./share-bodyfit.sh --duration 30m --secure

# Share frontend only
./share-bodyfit.sh --frontend-only
```

## 🚨 **FREE ACCOUNT LIMITATIONS**

**Important**: Ngrok free accounts have limitations that affect testing:

| Feature | Free Account | Paid Account |
|---------|--------------|--------------|
| **Simultaneous Tunnels** | **1 only** | Multiple |
| **Session Duration** | 2 hours max | Unlimited |
| **Bandwidth** | Limited | Unlimited |
| **Custom Domains** | ❌ No | ✅ Yes |

### 💡 **Current Setup Strategy**
- **Frontend Only**: Using 1 tunnel for main app (https://b2f7a1486fdb.ngrok-free.app)
- **Backend API**: Accessible through frontend proxy (works seamlessly)
- **Perfect for**: UI/UX testing, camera functionality, Nigerian market features

## Prerequisites

### 1. Install Ngrok

**macOS (Homebrew):**
```bash
brew install ngrok
```

**Manual Installation:**
1. Download from [ngrok.com/download](https://ngrok.com/download)
2. Extract and move to PATH
3. Verify: `ngrok version`

### 2. Setup Ngrok Account

1. Sign up: [ngrok.com/signup](https://ngrok.com/signup) (**FREE account works!**)
2. Get auth token: [dashboard.ngrok.com/get-started/your-authtoken](https://dashboard.ngrok.com/get-started/your-authtoken)
3. Configure: `ngrok authtoken YOUR_TOKEN_HERE`

### 3. Start BodyFit Services

Ensure both frontend and backend are running:
```bash
# Start BodyFit (if not already running)
./start-bodyfit.sh
```

Verify services:
- Frontend: http://localhost:4156
- Backend API: http://localhost:9156

## Sharing Options

### Option 1: Quick Share (Recommended)

```bash
./share-bodyfit.sh
```

**Features:**
- Shares both frontend and backend
- 2-hour session by default
- QR codes for mobile testing
- Automatic service detection

### Option 2: Secure Sharing

```bash
./share-bodyfit.sh --secure --duration 1h
```

**Features:**
- Password-protected access
- Custom session duration
- Generated credentials displayed

### Option 3: Frontend Only

```bash
./share-bodyfit.sh --frontend-only
```

**Use when:**
- Testing UI/UX only
- Backend is hosted elsewhere
- Quick design reviews

### Option 4: Backend Only

```bash
./share-bodyfit.sh --backend-only
```

**Use when:**
- API testing
- Integration testing
- Mobile app development

## Manual Ngrok Setup

If you prefer manual control:

```bash
# Start tunnels manually
./ngrok-tunnel.sh

# With custom authentication
./ngrok-tunnel.sh --auth "username:password"

# Single service tunnels
./ngrok-tunnel.sh --frontend-only
./ngrok-tunnel.sh --backend-only
```

## Configuration Files

### Environment Variables (`.env`)

```bash
# Ngrok Support
CORS_ORIGINS=http://localhost:4156,https://*.ngrok.io,https://*.ngrok-free.app
NGROK_AUTHTOKEN=your-ngrok-auth-token
PUBLIC_FRONTEND_URL=http://localhost:4156
PUBLIC_BACKEND_URL=http://localhost:9156
ENABLE_NGROK_CORS=true
```

### Ngrok Configuration (`ngrok.yml`)

The app includes pre-configured ngrok settings:

- **bodyfit-frontend**: Port 4156 tunnel
- **bodyfit-backend**: Port 9156 tunnel  
- **Security headers**: HTTPS, real IP forwarding
- **Profiles**: dev, secure, frontend-only, backend-only

## Testing Workflow

### For Remote Testers

1. **Receive Share Links**
   - Frontend URL: Main application interface
   - Backend URL: API documentation and endpoints

2. **Test on Multiple Devices**
   - Mobile phones (camera functionality)
   - Tablets (touch interface)
   - Different browsers
   - Various network conditions

3. **Focus Areas**
   - 📱 Camera access and photo capture
   - 📞 Nigerian phone number validation (+234...)
   - 💰 Payment flow testing (use test cards)
   - 📊 Measurement accuracy across devices
   - 🔄 Network resilience (slow/unstable connections)

### For Developers

1. **Monitor Traffic**
   - Ngrok dashboard: http://localhost:4040
   - Real-time request logs
   - Performance metrics
   - Error tracking

2. **Debug Issues**
   - Check CORS errors in browser console
   - Verify API endpoint accessibility
   - Monitor backend logs
   - Test authentication flows

## Security Considerations

### Built-in Protections

- **HTTPS Only**: All ngrok tunnels use TLS
- **CORS Validation**: Automatic origin checking
- **Request Logging**: Full audit trail
- **Time Limits**: Sessions expire automatically

### Best Practices

1. **Use Secure Mode** for sensitive testing
   ```bash
   ./share-bodyfit.sh --secure
   ```

2. **Limit Session Duration**
   ```bash
   ./share-bodyfit.sh --duration 30m
   ```

3. **Monitor Access** via ngrok dashboard

4. **Clean Up** when testing complete:
   ```bash
   # Stop sharing (Ctrl+C)
   # Sessions auto-expire
   ```

## Troubleshooting

### Common Issues

**Ngrok Not Authenticated**
```bash
# Solution: Set auth token
ngrok authtoken YOUR_TOKEN_HERE
```

**Services Not Running**
```bash
# Solution: Start BodyFit
./start-bodyfit.sh
# Then retry sharing
./share-bodyfit.sh
```

**CORS Errors**
- Check browser console
- Verify backend CORS settings
- Confirm ngrok URLs in environment

**Camera Not Working on Mobile**
```bash
# Ensure HTTPS (ngrok provides this automatically)
# Test on different mobile browsers
# Check camera permissions
```

### Getting Help

**Check Service Status:**
```bash
# Verify local services
curl http://localhost:4156
curl http://localhost:9156/health

# Check ngrok status
curl http://localhost:4040/api/tunnels
```

**Logs and Debugging:**
```bash
# View ngrok logs
tail -f /tmp/ngrok.log

# Check BodyFit logs
# (Check your application logs)
```

## Advanced Configuration

### Custom Domains (Paid Plans)

Edit `ngrok.yml`:
```yaml
tunnels:
  bodyfit-frontend:
    hostname: app.yourdomain.com
  bodyfit-backend:
    hostname: api.yourdomain.com
```

### Rate Limiting (Paid Plans)

```yaml
tunnels:
  bodyfit-frontend:
    policy:
      inbound:
        - name: "rate-limit"
          rate_limit:
            rate: 1000
            period: 1m
```

### Webhook Testing

The configuration includes a webhook tunnel for external integrations:
```yaml
tunnels:
  bodyfit-webhook:
    addr: 9156
    proto: http
```

## Production Considerations

### Before Production

1. **Remove Debug Settings**
   - Disable ngrok CORS in production
   - Remove development origins
   - Use proper domain configuration

2. **Security Hardening**
   - Implement proper authentication
   - Add rate limiting
   - Enable request validation
   - Setup monitoring/alerting

3. **Performance Testing**
   - Load testing via ngrok
   - Latency measurement
   - Mobile network testing
   - International access testing

### Production Deployment

This ngrok setup is for **development and testing only**. For production:

- Use proper reverse proxy (nginx, CloudFlare)
- Implement CDN for static assets
- Setup monitoring and analytics
- Use production-grade authentication
- Enable comprehensive logging

## Nigerian Market Specific Testing

### Focus Areas

1. **Network Conditions**
   - Test on MTN, Airtel, Glo, 9mobile networks
   - Simulate slow/unstable connections
   - Test data usage optimization

2. **Device Testing**
   - Popular Android devices in Nigeria
   - iOS devices (iPhones, iPads)
   - Budget smartphones
   - Various screen sizes

3. **Payment Integration**
   - Paystack integration testing
   - Flutterwave payment flows
   - USSD payment testing
   - Bank transfer verification

4. **Localization**
   - Naira (₦) currency display
   - Lagos timezone handling
   - Nigerian phone number formats
   - Local language support

### Regional Testing

**Lagos Testing:**
- Test from different ISPs
- Mobile network variations
- Peak/off-peak performance

**Abuja/Other States:**
- Inter-state connectivity
- Regional network differences
- Local ISP performance

## Support and Feedback

### Quick Commands Reference

```bash
# Start sharing
./share-bodyfit.sh

# Secure sharing
./share-bodyfit.sh --secure

# Frontend only
./share-bodyfit.sh --frontend-only

# Custom duration
./share-bodyfit.sh --duration 45m

# Stop sharing
# Press Ctrl+C in the terminal

# View help
./share-bodyfit.sh --help
```

### Getting More Help

- **Ngrok Documentation**: [ngrok.com/docs](https://ngrok.com/docs)
- **BodyFit Issues**: Check application logs and error messages
- **Nigerian Market Support**: Contact local development team

---

**Happy Testing! 🇳🇬**

*This guide enables seamless remote testing of BodyFit for the Nigerian market, ensuring broad accessibility and comprehensive device coverage.*