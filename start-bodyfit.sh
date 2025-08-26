#!/bin/bash

# BodyFit Measurement App - Quick Start Script
# Updated with uncommon ports to avoid conflicts

echo "🇳🇬 Starting BodyFit - Nigerian Body Measurement Platform"
echo "=================================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Check if required environment variables are set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  Warning: GEMINI_API_KEY not set. Cloud validation will be disabled."
    echo "   Export your Gemini API key: export GEMINI_API_KEY='your-key-here'"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads backend/logs ssl

# Copy environment file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating environment file..."
    cp backend/.env.example backend/.env
    echo "✅ Please edit backend/.env with your API keys before proceeding."
fi

echo ""
echo "🚀 Starting BodyFit services with updated ports..."
echo "   Database (PostgreSQL): localhost:7234"
echo "   Cache (Redis): localhost:5847" 
echo "   Backend API: localhost:9156"
echo "   Frontend: localhost:4156"
echo "   Nginx Proxy: localhost:8247"
echo ""

# Start the services
echo "🔄 Starting Docker containers..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service health..."

# Check database
if curl -f http://localhost:9156/ > /dev/null 2>&1; then
    echo "✅ Backend API is running at http://localhost:9156"
    echo "   📖 API Documentation: http://localhost:9156/docs"
else
    echo "❌ Backend API is not responding"
fi

# Check frontend (basic check)
if nc -z localhost 4156 > /dev/null 2>&1; then
    echo "✅ Frontend is running at http://localhost:4156"
else
    echo "❌ Frontend is not responding"
fi

# Check database
if nc -z localhost 7234 > /dev/null 2>&1; then
    echo "✅ PostgreSQL database is running on port 7234"
else
    echo "❌ Database is not responding"
fi

# Check Redis
if nc -z localhost 5847 > /dev/null 2>&1; then
    echo "✅ Redis cache is running on port 5847"
else
    echo "❌ Redis is not responding"
fi

echo ""
echo "🎉 BodyFit is starting up!"
echo "=================================================="
echo "📱 Frontend: http://localhost:4156"
echo "🔧 Backend API: http://localhost:9156"
echo "📚 API Docs: http://localhost:9156/docs"
echo "🌐 Nginx Proxy: http://localhost:8247"
echo ""
echo "💡 Nigerian Features:"
echo "   📞 Phone validation for all networks (MTN, Airtel, Glo, 9mobile)"
echo "   💬 WhatsApp integration ready"
echo "   💰 Pricing in Nigerian Naira (₦)"
echo "   🔒 NDPR compliance built-in"
echo ""
echo "📋 Processing Modes Available:"
echo "   🆓 FREE: Local MediaPipe processing"
echo "   ⭐ STANDARD (₦8): Hybrid MediaPipe + Gemini validation"
echo "   🏆 PREMIUM (₦25): Full cloud processing"
echo ""
echo "🆘 Support:"
echo "   📱 WhatsApp: +234-800-BODYFIT"
echo "   📧 Email: support@bodyfit.ng"
echo "   🐛 Issues: https://github.com/your-org/body-measurement-app/issues"
echo ""

# Show container status
echo "🐳 Container Status:"
docker-compose ps

echo ""
echo "✅ BodyFit is ready! Visit http://localhost:4156 to get started."
echo "💻 To stop: run './stop-bodyfit.sh' or 'docker-compose down'"