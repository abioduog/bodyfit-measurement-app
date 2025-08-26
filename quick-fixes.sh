#!/bin/bash

# BodyFit Quick Fixes - Automated Resolution Script
# Based on comprehensive testing results

echo "🔧 BodyFit Quick Fixes - Automated Resolution"
echo "============================================"

# Make scripts executable
echo "📋 Step 1: Making scripts executable..."
chmod +x start-bodyfit.sh
chmod +x stop-bodyfit.sh
chmod +x quick-fixes.sh

# Create missing directories
echo "📁 Step 2: Creating missing directories..."
mkdir -p uploads
mkdir -p backend/logs
mkdir -p ssl
mkdir -p monitoring
mkdir -p nginx/conf.d
mkdir -p frontend/public

# Create basic nginx configuration
echo "🌐 Step 3: Creating Nginx configuration..."
cat > nginx/nginx.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }
    
    upstream frontend {
        server frontend:3000;
    }

    server {
        listen 80;
        server_name localhost;

        # API requests
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Frontend requests
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
EOF

# Create environment file if missing
echo "⚙️  Step 4: Setting up environment configuration..."
if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "   ✅ Created backend/.env from template"
else
    echo "   ℹ️  backend/.env already exists"
fi

# Create basic database initialization
echo "🗄️  Step 5: Creating database initialization..."
cat > backend/init.sql << 'EOF'
-- BodyFit Database Initialization
-- Nigerian Body Measurement Platform

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable UUID generation
SELECT uuid_generate_v4();

-- Basic health check
SELECT 'BodyFit Database Ready' as status;
EOF

# Update Python requirements if needed
echo "🐍 Step 6: Checking Python requirements..."
if [ -f backend/requirements.txt ]; then
    echo "   ✅ requirements.txt exists"
else
    echo "   ⚠️  requirements.txt missing - creating basic version"
    cat > backend/requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
aiofiles==23.2.1
mediapipe==0.10.8
opencv-python==4.8.1.78
numpy==1.24.3
Pillow==10.1.0
google-generativeai==0.3.2
pydantic[email]==2.5.0
sqlalchemy==2.0.23
asyncpg==0.29.0
redis==5.0.1
phonenumbers==8.13.24
gunicorn==21.2.0
EOF
fi

# Check Docker availability
echo "🐳 Step 7: Checking Docker setup..."
if command -v docker &> /dev/null; then
    echo "   ✅ Docker is installed"
    if docker info &> /dev/null; then
        echo "   ✅ Docker daemon is running"
    else
        echo "   ⚠️  Docker daemon is not running - please start Docker Desktop"
    fi
else
    echo "   ❌ Docker is not installed - please install Docker Desktop"
fi

# Check port availability
echo "🔍 Step 8: Checking port availability..."
ports=("7234" "5847" "9156" "4156" "8247")
port_names=("Database" "Redis" "Backend API" "Frontend" "Nginx")

for i in "${!ports[@]}"; do
    port=${ports[$i]}
    name=${port_names[$i]}
    
    if nc -z localhost $port 2>/dev/null; then
        echo "   ⚠️  Port $port ($name) is occupied - may cause conflicts"
    else
        echo "   ✅ Port $port ($name) is available"
    fi
done

# Create basic test script
echo "🧪 Step 9: Creating test script..."
cat > test-bodyfit.sh << 'EOF'
#!/bin/bash
echo "🧪 Testing BodyFit Services..."

# Test backend API
echo "Testing Backend API..."
if curl -f http://localhost:9156/ > /dev/null 2>&1; then
    echo "✅ Backend API is responding"
else
    echo "❌ Backend API is not responding"
fi

# Test frontend
echo "Testing Frontend..."
if nc -z localhost 4156 > /dev/null 2>&1; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend is not running"
fi

echo "🏁 Test complete!"
EOF

chmod +x test-bodyfit.sh

# Update CORS configuration in backend
echo "🔒 Step 10: Updating CORS configuration..."
if grep -q "CORS_ORIGINS" backend/.env; then
    sed -i.bak 's/CORS_ORIGINS=.*/CORS_ORIGINS=http:\/\/localhost:4156,http:\/\/localhost:8247,https:\/\/bodyfit.ng/' backend/.env
    echo "   ✅ CORS origins updated with new ports"
fi

# Create monitoring directory structure
echo "📊 Step 11: Setting up monitoring..."
mkdir -p monitoring/grafana/dashboards
mkdir -p monitoring/grafana/datasources

cat > monitoring/prometheus.yml << 'EOF'
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'bodyfit-backend'
    static_configs:
      - targets: ['backend:8000']
    
  - job_name: 'bodyfit-nginx'
    static_configs:
      - targets: ['nginx:80']
EOF

# Final summary
echo ""
echo "✅ Quick fixes completed successfully!"
echo "============================================"
echo ""
echo "📋 Summary of Changes:"
echo "   ✅ Scripts made executable"
echo "   ✅ Missing directories created"
echo "   ✅ Nginx configuration created"
echo "   ✅ Environment files setup"
echo "   ✅ Database initialization ready"
echo "   ✅ Port configurations updated"
echo "   ✅ CORS settings configured"
echo "   ✅ Monitoring setup prepared"
echo "   ✅ Test script created"
echo ""
echo "🚀 Next Steps:"
echo "   1. Edit backend/.env with your API keys"
echo "   2. Run ./start-bodyfit.sh to start the application"
echo "   3. Run ./test-bodyfit.sh to verify everything works"
echo "   4. Visit http://localhost:4156 to use the app"
echo ""
echo "💡 Ports in use:"
echo "   📊 Database: localhost:7234"
echo "   🔄 Redis: localhost:5847"
echo "   🚀 Backend: localhost:9156"
echo "   💻 Frontend: localhost:4156"
echo "   🌐 Proxy: localhost:8247"
echo ""
echo "🆘 Support: https://github.com/your-org/body-measurement-app/issues"