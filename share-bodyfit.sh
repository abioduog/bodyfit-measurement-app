#!/bin/bash

# BodyFit Share Script
# One-command setup for remote testing

set -e

echo "🌍 BodyFit Remote Testing Setup"
echo "==============================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# Default settings
SHARE_TYPE="full"
DURATION="2h"
AUTH_ENABLED=false
QR_ENABLED=true

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --frontend-only)
            SHARE_TYPE="frontend"
            shift
            ;;
        --backend-only)
            SHARE_TYPE="backend"
            shift
            ;;
        --duration)
            DURATION="$2"
            shift 2
            ;;
        --secure)
            AUTH_ENABLED=true
            shift
            ;;
        --no-qr)
            QR_ENABLED=false
            shift
            ;;
        -h|--help)
            echo ""
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --frontend-only    Share frontend only"
            echo "  --backend-only     Share backend API only"
            echo "  --duration TIME    Sharing duration (default: 2h)"
            echo "  --secure           Enable password protection"
            echo "  --no-qr            Disable QR code generation"
            echo "  -h, --help         Show this help"
            echo ""
            echo "Examples:"
            echo "  $0                           # Share full app for 2 hours"
            echo "  $0 --frontend-only --secure  # Share frontend with password"
            echo "  $0 --duration 30m            # Share for 30 minutes"
            echo ""
            exit 0
            ;;
        *)
            echo -e "${RED}❌ Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

echo -e "${BLUE}📋 Configuration:${NC}"
echo "   Share type: $SHARE_TYPE"
echo "   Duration: $DURATION"
echo "   Security: $([ "$AUTH_ENABLED" = true ] && echo "Enabled" || echo "Disabled")"
echo "   QR codes: $([ "$QR_ENABLED" = true ] && echo "Enabled" || echo "Disabled")"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check port
check_port() {
    local port=$1
    nc -z localhost $port 2>/dev/null
}

# Function to generate QR code
generate_qr() {
    local url=$1
    local label=$2
    
    if command_exists qrencode; then
        echo -e "${CYAN}📱 $label QR Code:${NC}"
        echo "$url" | qrencode -t UTF8
        echo ""
    elif command_exists curl; then
        echo -e "${CYAN}📱 $label QR Code: https://qr-server.com/api/v1/create-qr-code/?size=150x150&data=${url}${NC}"
        echo ""
    fi
}

# Step 1: Check prerequisites
echo "🔍 Checking prerequisites..."

# Check if BodyFit is running
SERVICES_RUNNING=0

if check_port 4156; then
    echo -e "${GREEN}✅ Frontend service detected${NC}"
    SERVICES_RUNNING=$((SERVICES_RUNNING + 1))
    FRONTEND_RUNNING=true
else
    echo -e "${YELLOW}⚠️  Frontend not running on port 4156${NC}"
    FRONTEND_RUNNING=false
fi

if check_port 9156; then
    echo -e "${GREEN}✅ Backend service detected${NC}"
    SERVICES_RUNNING=$((SERVICES_RUNNING + 1))
    BACKEND_RUNNING=true
else
    echo -e "${YELLOW}⚠️  Backend not running on port 9156${NC}"
    BACKEND_RUNNING=false
fi

if [ $SERVICES_RUNNING -eq 0 ]; then
    echo -e "${RED}❌ No BodyFit services running${NC}"
    echo ""
    echo "🚀 Start BodyFit first:"
    echo "   ./start-bodyfit.sh"
    echo ""
    read -p "Start BodyFit now? (y/n): " start_now
    
    if [[ $start_now =~ ^[Yy]$ ]]; then
        echo -e "${BLUE}🔄 Starting BodyFit...${NC}"
        ./start-bodyfit.sh
        
        echo "⏳ Waiting for services to start..."
        sleep 15
        
        # Recheck services
        if check_port 4156; then
            FRONTEND_RUNNING=true
            SERVICES_RUNNING=$((SERVICES_RUNNING + 1))
        fi
        if check_port 9156; then
            BACKEND_RUNNING=true
            SERVICES_RUNNING=$((SERVICES_RUNNING + 1))
        fi
    else
        echo -e "${RED}❌ Cannot share without running services${NC}"
        exit 1
    fi
fi

# Check ngrok installation
if ! command_exists ngrok; then
    echo -e "${RED}❌ Ngrok not installed${NC}"
    echo ""
    echo "📥 Quick install:"
    if command_exists brew; then
        echo "   brew install ngrok"
    else
        echo "   Visit: https://ngrok.com/download"
    fi
    echo ""
    echo "🔑 After install:"
    echo "   1. Sign up: https://ngrok.com/signup"
    echo "   2. Get token: https://dashboard.ngrok.com/get-started/your-authtoken"
    echo "   3. Run: ngrok authtoken YOUR_TOKEN"
    exit 1
fi

# Step 2: Prepare ngrok arguments
NGROK_ARGS=""

if [ "$AUTH_ENABLED" = true ]; then
    # Generate random password
    AUTH_USER="bodyfit"
    AUTH_PASS=$(openssl rand -base64 12 | tr -d "=+/" | cut -c1-8)
    NGROK_ARGS="--auth $AUTH_USER:$AUTH_PASS"
    echo -e "${MAGENTA}🔒 Password protection enabled${NC}"
    echo -e "${MAGENTA}   Username: $AUTH_USER${NC}"
    echo -e "${MAGENTA}   Password: $AUTH_PASS${NC}"
    echo ""
fi

case $SHARE_TYPE in
    frontend)
        if [ "$FRONTEND_RUNNING" = false ]; then
            echo -e "${RED}❌ Frontend not running${NC}"
            exit 1
        fi
        NGROK_ARGS="$NGROK_ARGS --frontend-only"
        ;;
    backend)
        if [ "$BACKEND_RUNNING" = false ]; then
            echo -e "${RED}❌ Backend not running${NC}"
            exit 1
        fi
        NGROK_ARGS="$NGROK_ARGS --backend-only"
        ;;
    full)
        if [ "$FRONTEND_RUNNING" = false ] || [ "$BACKEND_RUNNING" = false ]; then
            echo -e "${YELLOW}⚠️  Not all services running, sharing available services${NC}"
        fi
        ;;
esac

# Step 3: Start sharing
echo -e "${BLUE}🚀 Starting remote access...${NC}"
echo ""

# Create a background process to get URLs after ngrok starts
(
    sleep 5
    
    echo -e "${GREEN}🎉 BodyFit is now accessible remotely!${NC}"
    echo "=============================================="
    
    # Get tunnel URLs
    if command_exists curl; then
        TUNNEL_DATA=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null)
        
        if [ -n "$TUNNEL_DATA" ] && command_exists jq; then
            # Parse URLs with jq
            FRONTEND_URL=$(echo "$TUNNEL_DATA" | jq -r '.tunnels[] | select(.name == "bodyfit-frontend") | .public_url' 2>/dev/null | head -1)
            BACKEND_URL=$(echo "$TUNNEL_DATA" | jq -r '.tunnels[] | select(.name == "bodyfit-backend") | .public_url' 2>/dev/null | head -1)
        fi
    fi
    
    echo ""
    echo -e "${CYAN}🔗 Share these URLs with testers:${NC}"
    echo "=================================="
    
    if [ "$SHARE_TYPE" = "full" ] || [ "$SHARE_TYPE" = "frontend" ]; then
        if [ -n "$FRONTEND_URL" ] && [ "$FRONTEND_URL" != "null" ]; then
            echo -e "${GREEN}📱 Main App (Frontend):${NC}"
            echo "   $FRONTEND_URL"
            
            if [ "$QR_ENABLED" = true ]; then
                generate_qr "$FRONTEND_URL" "Frontend"
            fi
        fi
    fi
    
    if [ "$SHARE_TYPE" = "full" ] || [ "$SHARE_TYPE" = "backend" ]; then
        if [ -n "$BACKEND_URL" ] && [ "$BACKEND_URL" != "null" ]; then
            echo -e "${GREEN}🔧 API Endpoint (Backend):${NC}"
            echo "   $BACKEND_URL"
            echo "   📖 API Docs: $BACKEND_URL/docs"
            
            if [ "$QR_ENABLED" = true ]; then
                generate_qr "$BACKEND_URL/docs" "API Documentation"
            fi
        fi
    fi
    
    if [ "$AUTH_ENABLED" = true ]; then
        echo ""
        echo -e "${MAGENTA}🔒 Login Credentials:${NC}"
        echo "   Username: $AUTH_USER"
        echo "   Password: $AUTH_PASS"
    fi
    
    echo ""
    echo -e "${BLUE}📊 Monitoring:${NC}"
    echo "   Dashboard: http://localhost:4040"
    echo "   Duration: $DURATION"
    
    echo ""
    echo -e "${YELLOW}💡 Testing Instructions for Remote Users:${NC}"
    echo "========================================="
    echo "1. 📱 Open the frontend URL on any device"
    echo "2. 📷 Test camera functionality on mobile devices"
    echo "3. 📞 Use Nigerian phone numbers (+234...)"
    echo "4. 🔄 Try all measurement modes (Free, Standard, Premium)"
    echo "5. 📤 Test photo upload and processing"
    echo "6. 📋 Verify measurement results and exports"
    
    if [ "$AUTH_ENABLED" = true ]; then
        echo "7. 🔐 Enter login credentials when prompted"
    fi
    
    echo ""
    echo -e "${GREEN}✨ Happy testing! Press Ctrl+C to stop sharing.${NC}"
    
) &

# Step 4: Start ngrok tunnel
echo -e "${BLUE}🔄 Initializing secure tunnels...${NC}"

# Set timeout for the sharing session
if command_exists timeout; then
    timeout_cmd="timeout ${DURATION}"
else
    timeout_cmd=""
fi

# Start ngrok with our script
exec $timeout_cmd ./ngrok-tunnel.sh $NGROK_ARGS

# This will be reached if timeout expires
echo ""
echo -e "${YELLOW}⏰ Sharing session expired after $DURATION${NC}"
echo -e "${GREEN}✅ BodyFit sharing completed successfully${NC}"