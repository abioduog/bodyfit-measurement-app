# BodyFit - Nigerian Body Measurement Platform

[![Nigerian Market](https://img.shields.io/badge/Market-Nigeria%20🇳🇬-green.svg)](https://bodyfit.ng)
[![Processing](https://img.shields.io/badge/ML%2FCV-MediaPipe%20%2B%20Gemini-blue.svg)](https://github.com/google/mediapipe)
[![Accuracy](https://img.shields.io/badge/Accuracy-±2--3cm-brightgreen.svg)](https://bodyfit.ng/accuracy)
[![Cost](https://img.shields.io/badge/Cost-₦8%2Fsession-orange.svg)](https://bodyfit.ng/pricing)

> Professional photo-based body measurement system optimized for the Nigerian fashion industry. Combines local MediaPipe processing with Google Gemini Vision API for accurate, cost-effective measurements.

## 🎯 Key Features

- **📸 4-Photo Measurement**: Front, Side, Back, Arm-relaxed capture workflow
- **🤖 Hybrid AI Processing**: MediaPipe (local) + Google Gemini Vision (cloud validation)
- **💰 Cost-Effective**: Starting from FREE (local-only) to ₦25 (premium cloud)
- **🇳🇬 Nigerian Optimized**: WhatsApp integration, local phone validation, NDPR compliance
- **📏 High Accuracy**: ±2-3cm target accuracy with tape measurement verification
- **⚡ Fast Processing**: <45 seconds total processing time
- **📱 Mobile-First**: PWA-ready for Nigerian mobile networks

## 🏗 Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   FastAPI        │    │   ML/CV         │
│   Next.js/HTML  │◄──►│   Backend        │◄──►│   Processing    │
│   Tailwind CSS  │    │   + Nigerian     │    │   MediaPipe     │
│   PWA Ready     │    │   Market Utils   │    │   + Gemini      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                        │
         │                        ▼                        ▼
         │               ┌──────────────────┐    ┌─────────────────┐
         │               │   PostgreSQL     │    │   File Storage  │
         │               │   + Redis        │    │   (DO Spaces)   │
         │               │   Database       │    │   + CDN         │
         │               └──────────────────┘    └─────────────────┘
         │
         ▼
┌─────────────────┐
│   Nigerian      │
│   Integrations  │
│   WhatsApp API  │
│   Payment APIs  │
└─────────────────┘
```

## 🚀 Quick Start

### 🌍 **LIVE TESTING NOW** *(For Testers)*

**🔗 Test URL**: https://b2f7a1486fdb.ngrok-free.app  
**📱 Status**: ✅ Live and ready for testing  
**📖 Tester Guide**: See [TESTER_HANDBOOK.md](TESTER_HANDBOOK.md)  

*Click the URL above to test the live app from any device!*

### 🔧 **Remote Testing Setup** *(For Developers)*

```bash
# Check current tunnel
curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'

# Start new tunnel  
ngrok http 4156

# Complete guide
./ngrok-tunnel.sh
```

📚 **Full Remote Testing Guide**: [NGROK_QUICK_START.md](NGROK_QUICK_START.md)

### For End Users

📖 **Complete Tutorial**: See [USER_TUTORIAL.md](USER_TUTORIAL.md) for detailed guides:

- 👤 **Clients**: Getting accurate measurements
- ✂️ **Tailors**: Managing client sessions  
- 👔 **Business Owners**: Operations management
- 🔧 **Administrators**: System configuration

### Development Setup

```bash
# Clone the repository
git clone https://github.com/your-org/body-measurement-app.git
cd body-measurement-app

# Set up environment variables
cp backend/.env.example backend/.env
# Edit backend/.env with your API keys

# Quick start with automated setup
./quick-fixes.sh    # Run fixes and setup
./start-bodyfit.sh  # Start all services

# Or start manually with Docker
docker-compose up -d

# Or run individual components:

# Backend (FastAPI)
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 9156

# Frontend (Development)
# Open frontend/index.html in browser or use:
cd frontend && python -m http.server 4156
```

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your-google-gemini-api-key
JWT_SECRET_KEY=your-super-secret-jwt-key

# Optional
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:7234/bodyfit
REDIS_URL=redis://localhost:5847/0
USD_TO_NAIRA_RATE=1650
WHATSAPP_ACCESS_TOKEN=your-whatsapp-api-token
```

## 💻 Tech Stack

### Core Technologies
- **Frontend**: HTML5/CSS3/JavaScript (upgrading to Next.js)
- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL + Redis
- **ML/CV**: MediaPipe + OpenCV + Google Gemini Vision API

### Nigerian Market Integrations
- **Communications**: WhatsApp Business API
- **Payments**: Paystack, Flutterwave (planned)
- **Compliance**: NDPR (Nigerian Data Protection Regulation)
- **Infrastructure**: DigitalOcean Droplets + Spaces

## 📊 Processing Modes & Pricing

| Mode | Cost | Description | Use Case |
|------|------|-------------|----------|
| **Basic** | FREE | Local MediaPipe only | Budget-conscious tailors |
| **Standard** | ₦8/session | MediaPipe + Gemini validation | Recommended for most |
| **Premium** | ₦25/session | Full cloud processing | High-end fashion houses |

### Cost Breakdown (Standard Mode)
- API calls: ₦5.25
- Storage (90 days): ₦0.50
- Processing: ₦2.25
- **Total**: ₦8.00 per session

## 🎯 Measurement Schema

35 standardized measurements in centimeters:

### Personal Info
- Date, Client Name, Phone, Email, Location, Garment Type, Height

### Body Measurements
- **Upper**: Neck, Shoulder Width, Bust/Chest, Underbust, Back Width
- **Core**: Waist, High Hip, Full Hip, Rise
- **Lower**: Thigh, Knee, Calf, Ankle, Inseam, Outseam
- **Arms**: Bicep, Elbow, Wrist, Sleeve Length
- **Lengths**: Front/Back Waist Length, Shoulder to Knee/Floor

### Accuracy Targets
- **Circumferences**: ±2-3cm (with tape verification)
- **Lengths**: ±2-4cm
- **Confidence Scoring**: 0.0-1.0 per measurement

## 🔧 API Reference

### Core Endpoints

```bash
# Create measurement session
POST /api/v1/sessions
{
  "client_name": "Adebayo Johnson",
  "phone": "+2348012345678",
  "height_cm": 175.5,
  "processing_mode": "hybrid_validation"
}

# Upload photo
POST /api/v1/sessions/{session_id}/upload
FormData: file, view_type

# Start processing
POST /api/v1/sessions/{session_id}/process

# Check job status
GET /api/v1/jobs/{job_id}

# Get measurements
GET /api/v1/sessions/{session_id}/measurements
```

### Nigerian Market Features

```bash
# Phone validation
NigerianPhoneValidator.validate_phone("+2348012345678")
# Returns: (True, NetworkOperator.MTN, "+2348012345678")

# WhatsApp message generation
WhatsAppMessageTemplate.measurement_invitation(
  client_name="Adebayo", 
  session_id="SESS123", 
  tailor_name="Lagos Tailors"
)

# Cost calculation
CostOptimizer().calculate_session_cost(
  processing_mode="hybrid",
  use_cloud_validation=True
)
```

## 🧪 Testing

```bash
# Run backend tests
cd backend
pytest tests/ -v

# Test Nigerian market features
python nigerian_market.py

# Test measurement processor
python -m pytest tests/test_measurement_processor.py

# Load testing
locust -f tests/locust_load_test.py
```

## 🚀 Deployment

### DigitalOcean Droplets (Recommended)

```bash
# Production deployment
docker-compose -f docker-compose.prod.yml up -d

# With monitoring
docker-compose --profile monitoring up -d

# SSL setup with Let's Encrypt
./scripts/setup-ssl.sh bodyfit.ng
```

### Infrastructure Requirements
- **Minimum**: 2GB RAM, 2 vCPU, 50GB SSD
- **Recommended**: 4GB RAM, 2 vCPU, 100GB SSD
- **Monthly Cost**: ~₦35,000 ($21 USD)

## 📈 Performance Metrics

### Target Performance
- **Photo Upload**: <15s on 4G networks
- **ML Processing**: <10s per image on CPU
- **Total Session**: <45s end-to-end
- **Accuracy**: ±2-4cm vs manual measurements
- **Uptime**: 99.5% availability

### Monitoring
- **Prometheus**: Metrics collection
- **Grafana**: Dashboard and alerting
- **Sentry**: Error tracking
- **Custom**: Nigerian network performance

## 🇳🇬 Nigerian Market Compliance

### NDPR (Nigerian Data Protection Regulation)
- ✅ Explicit consent collection
- ✅ Data subject rights (access, rectification, erasure)
- ✅ Automated photo deletion (90 days)
- ✅ Local data processing preference
- ✅ Breach notification procedures

### Business Compliance
- ✅ CAC registration ready
- ✅ NITDA compliance framework
- ✅ CBN guidelines for fintech integration
- ✅ Lagos State business registration

## 🤝 Contributing

We welcome contributions from the Nigerian tech community!

```bash
# Fork and clone
git fork https://github.com/your-org/body-measurement-app
git clone https://github.com/your-username/body-measurement-app

# Create feature branch
git checkout -b feature/nigerian-optimization

# Make changes and test
pytest tests/
black . --check

# Submit PR
git push origin feature/nigerian-optimization
```

### Development Guidelines
- Follow Nigerian market requirements
- Test with local phone numbers and addresses
- Consider mobile-first design for Nigerian users
- Include cost optimization considerations

## 📞 Support

### For Developers
- 📧 Email: tech@bodyfit.ng
- 💬 Discord: [BodyFit Developers](https://discord.gg/bodyfit-dev)
- 📖 Docs: https://docs.bodyfit.ng

### For Nigerian Businesses
- 📱 WhatsApp: [+234-800-BODYFIT](https://wa.me/2348002639348)
- 📞 Call: 0800-BODYFIT (0800-263-9348)
- 🏢 Office: Lagos, Nigeria

### Business Hours
- **Nigeria**: Mon-Fri 8AM-6PM WAT
- **Support**: 24/7 via WhatsApp
- **Emergency**: Same-day response guaranteed

## 📄 License

MIT License - see [LICENSE.md](LICENSE.md)

**Commercial Use**: Free for Nigerian businesses under 1000 sessions/month

---

<div align="center">

**Made with ❤️ for Nigerian Fashion Industry**

[Website](https://bodyfit.ng) • [Documentation](https://docs.bodyfit.ng) • [WhatsApp](https://wa.me/2348002639348)

</div>