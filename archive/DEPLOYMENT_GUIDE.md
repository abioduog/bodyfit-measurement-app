# BodyFit Deployment Guide

## Quick Deployment (30 seconds)

📖 **Need Help Using BodyFit?** See [USER_TUTORIAL.md](USER_TUTORIAL.md) for complete guides for all user types.

### Prerequisites
- Docker Desktop installed and running
- Git installed
- 4GB+ RAM available

### One-Command Setup

```bash
# Clone and setup
git clone https://github.com/your-org/body-measurement-app.git
cd body-measurement-app

# Automated setup and launch
./quick-fixes.sh && ./start-bodyfit.sh
```

### Verify Deployment

```bash
# Test all services
./test-bodyfit.sh

# Access application
open http://localhost:4156
```

## Service URLs (Production-Ready Ports)

| Service | URL | Purpose |
|---------|-----|---------|
| **Frontend** | http://localhost:4156 | Main application |
| **Backend API** | http://localhost:9156 | REST API |
| **API Documentation** | http://localhost:9156/docs | OpenAPI/Swagger |
| **Database** | localhost:7234 | PostgreSQL |
| **Redis Cache** | localhost:5847 | Session cache |
| **Nginx Proxy** | http://localhost:8247 | Load balancer |
| **Prometheus** | http://localhost:3847 | Metrics |
| **Grafana** | http://localhost:3967 | Monitoring |

## Environment Configuration

### Required Environment Variables

Create `backend/.env`:

```bash
# Essential
GEMINI_API_KEY=your-google-gemini-api-key
JWT_SECRET_KEY=your-super-secret-jwt-key-min-32-chars

# Database (automatically configured)
DATABASE_URL=postgresql+asyncpg://bodyfit:password@db:5432/bodyfit_db
REDIS_URL=redis://redis:6379/0

# Nigerian Market
USD_TO_NAIRA_RATE=1650
DEFAULT_TIMEZONE=Africa/Lagos

# Processing
DEFAULT_PROCESSING_MODE=hybrid_validation
ENABLE_CLOUD_VALIDATION=true

# CORS (pre-configured)
CORS_ORIGINS=http://localhost:4156,http://localhost:8247,https://bodyfit.ng
```

### Google Gemini API Setup

1. Visit https://makersuite.google.com/app/apikey
2. Create new API key
3. Add to `backend/.env` as `GEMINI_API_KEY`

## Processing Modes & Costs

| Mode | Description | Cost | Use Case |
|------|-------------|------|----------|
| **Basic** | Local MediaPipe only | FREE | Budget-conscious tailors |
| **Standard** | MediaPipe + Gemini validation | ₦8/session | Recommended for most |
| **Premium** | Full cloud processing | ₦25/session | High-end fashion houses |

## Nigerian Market Features

### Phone Validation
Supports all major networks:
- MTN: +234701, +234703, +234704, +234706, +234708, +234802, +234803, +234804, +234805, +234806, +234807, +234808, +234809, +234810, +234811, +234812, +234813, +234814, +234816, +234903, +234906, +234913, +234916
- Airtel: +234701, +234708, +234802, +234808, +234812, +234901, +234902, +234904, +234907, +234912
- Glo: +234705, +234805, +234807, +234811, +234815, +234905, +234915
- 9mobile: +234809, +234817, +234818, +234908, +234909

### WhatsApp Integration
Pre-configured message templates for:
- Measurement invitations
- Session completion notifications
- Results sharing

### NDPR Compliance
Built-in data protection features:
- Explicit consent collection
- Automated data deletion (90 days)
- Data subject access rights
- Breach notification procedures

## Troubleshooting

### Common Issues

#### Port Conflicts
```bash
# Check if ports are occupied
netstat -tuln | grep -E ":(4156|9156|7234|5847|8247)"

# Kill processes if needed
sudo lsof -ti:4156 | xargs kill -9
```

#### Docker Issues
```bash
# Restart Docker Desktop
# Then run:
docker system prune -f
docker-compose down -v
./start-bodyfit.sh
```

#### Database Connection
```bash
# Check database logs
docker-compose logs db

# Reset database
docker-compose down -v
docker-compose up -d db
```

### Health Checks

```bash
# Backend API health
curl http://localhost:9156/health

# Database connectivity
docker-compose exec db psql -U bodyfit -d bodyfit_db -c "SELECT 1;"

# Redis connectivity  
docker-compose exec redis redis-cli ping
```

## Performance Optimization

### Recommended Server Specs

#### Minimum (Development)
- 2GB RAM
- 2 vCPU
- 20GB Storage
- 10 concurrent users

#### Production (Nigerian Market)
- 4GB RAM
- 2-4 vCPU  
- 100GB SSD
- 100 concurrent users
- ~₦35,000/month (~$21 USD)

### Scaling Considerations

#### Horizontal Scaling
- Load balance multiple backend instances
- Separate database server
- CDN for static assets
- Redis cluster for sessions

#### Nigerian Network Optimization
- Compress images for 3G/4G networks
- Implement progressive image loading
- Cache static assets aggressively
- Use Nigerian CDN endpoints

## Security Checklist

### Pre-Production
- [ ] Change all default passwords
- [ ] Enable SSL/TLS (use provided `setup-ssl.sh`)
- [ ] Configure firewall rules
- [ ] Set up automated backups
- [ ] Enable monitoring alerts
- [ ] Rotate API keys
- [ ] Review CORS settings

### Secrets Management
```bash
# Never commit these files
echo "backend/.env" >> .gitignore
echo "ssl/*.key" >> .gitignore
echo "ssl/*.pem" >> .gitignore
```

## Monitoring & Alerts

### Built-in Monitoring

Access Grafana dashboard: http://localhost:3967

Default dashboards:
- Application performance
- Database metrics  
- Nigerian network performance
- Cost tracking
- Error rates

### Custom Alerts
Configure alerts for:
- API response time > 2s
- Database connections > 80%
- Error rate > 5%
- Gemini API quota exceeded

## Backup & Recovery

### Automated Backups
```bash
# Database backup script (included)
./scripts/backup-database.sh

# Files backup
tar -czf backup-$(date +%Y%m%d).tar.gz uploads/ ssl/ backend/logs/
```

### Disaster Recovery
1. Restore database from backup
2. Redeploy application
3. Restore uploaded files
4. Update DNS if needed

## Production Deployment

### DigitalOcean (Recommended)

```bash
# Create droplet
doctl compute droplet create bodyfit-prod \
  --size s-2vcpu-4gb \
  --image ubuntu-22-04-x64 \
  --region fra1

# Deploy application
scp -r . root@droplet-ip:/app
ssh root@droplet-ip "cd /app && ./quick-fixes.sh && ./start-bodyfit.sh"
```

### SSL Setup
```bash
# Automated SSL with Let's Encrypt
./scripts/setup-ssl.sh yourdomain.com
```

## Support & Maintenance

### Log Files
- Application: `backend/logs/`
- Database: `docker-compose logs db`
- Nginx: `docker-compose logs nginx`

### Performance Monitoring
- Prometheus metrics: http://localhost:3847
- Grafana dashboards: http://localhost:3967
- API metrics: http://localhost:9156/metrics

### Nigerian Business Support
- WhatsApp: +234-800-BODYFIT
- Email: support@bodyfit.ng
- Business hours: 8AM-6PM WAT

## Cost Management

### Monthly Estimates (Nigerian Market)

| Component | Cost (₦) | Cost ($) | 
|-----------|----------|----------|
| Server hosting | 35,000 | 21 |
| Gemini API (1000 sessions) | 8,000 | 5 |
| Storage | 5,000 | 3 |
| Monitoring | 3,000 | 2 |
| **Total** | **51,000** | **$31** |

### Cost Optimization
- Use hybrid processing mode (₦8 vs ₦25)
- Implement caching for repeated requests
- Compress images before API calls
- Monitor and alert on quota usage

---

**Ready to revolutionize Nigerian fashion industry!** 🇳🇬✨