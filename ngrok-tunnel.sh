#!/bin/bash

# BodyFit Ngrok Tunnel Script
# Creates secure tunnels for remote testing

set -e

echo "🌍 BodyFit Ngrok Tunnel Setup"
echo "============================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo -e "${RED}❌ Ngrok is not installed${NC}"
    echo ""
    echo "📥 Install ngrok:"
    echo "1. Visit: https://ngrok.com/download"
    echo "2. Or use Homebrew: brew install ngrok"
    echo "3. Sign up for free account: https://ngrok.com/signup"
    echo "4. Get auth token: https://dashboard.ngrok.com/get-started/your-authtoken"
    echo "5. Run: ngrok authtoken YOUR_TOKEN"
    exit 1
fi

# Check for existing tunnels first
EXISTING_TUNNELS=""
if command -v curl &> /dev/null; then
    EXISTING_TUNNELS=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o '"public_url":"[^"]*"' | cut -d'"' -f4 | head -1)
fi

if [ -n "$EXISTING_TUNNELS" ]; then
    echo -e "${GREEN}🔗 Found existing tunnel: $EXISTING_TUNNELS${NC}"
    echo ""
    read -p "Use existing tunnel? (y/n): " use_existing
    
    if [[ $use_existing =~ ^[Yy]$ ]]; then
        echo -e "${GREEN}✅ Using existing tunnel${NC}"
        echo "📱 Share this URL: $EXISTING_TUNNELS"
        echo "📊 Monitor at: http://localhost:4040"
        echo ""
        echo -e "${BLUE}Press Enter to continue or Ctrl+C to exit${NC}"
        read -r
        exit 0
    fi
fi

# Check if ngrok is authenticated (improved method)
if ! command -v ngrok &> /dev/null || ! ngrok config check &>/dev/null; then
    echo -e "${YELLOW}⚠️  Ngrok authentication required${NC}"
    echo ""
    echo "🔑 Setup authentication:"
    echo "1. Get your auth token: https://dashboard.ngrok.com/get-started/your-authtoken"
    echo "2. Run: ngrok authtoken YOUR_TOKEN"
    echo ""
    read -p "Enter your ngrok auth token (or press Enter to skip): " authtoken
    
    if [ -n "$authtoken" ]; then
        ngrok authtoken "$authtoken"
        echo -e "${GREEN}✅ Auth token saved${NC}"
    else
        echo -e "${RED}❌ Cannot proceed without authentication${NC}"
        echo "Please run: ngrok authtoken YOUR_TOKEN"
        exit 1
    fi
fi

# Function to check if port is in use
check_port() {
    local port=$1
    if nc -z localhost $port 2>/dev/null; then
        return 0
    else
        return 1
    fi
}

# Check if BodyFit services are running
echo ""
echo "🔍 Checking BodyFit services..."

if check_port 4156; then
    echo -e "${GREEN}✅ Frontend running on port 4156${NC}"
    FRONTEND_RUNNING=true
else
    echo -e "${YELLOW}⚠️  Frontend not running on port 4156${NC}"
    FRONTEND_RUNNING=false
fi

if check_port 9156; then
    echo -e "${GREEN}✅ Backend running on port 9156${NC}"
    BACKEND_RUNNING=true
else
    echo -e "${YELLOW}⚠️  Backend not running on port 9156${NC}"
    BACKEND_RUNNING=false
fi

if [ "$FRONTEND_RUNNING" = false ] && [ "$BACKEND_RUNNING" = false ]; then
    echo -e "${RED}❌ No BodyFit services detected${NC}"
    echo ""
    echo "🚀 Start BodyFit first:"
    echo "./start-bodyfit.sh"
    echo ""
    read -p "Would you like to start BodyFit now? (y/n): " start_bodyfit
    
    if [[ $start_bodyfit =~ ^[Yy]$ ]]; then
        echo "🔄 Starting BodyFit..."
        ./start-bodyfit.sh
        sleep 10
        
        # Recheck services
        if check_port 4156; then
            FRONTEND_RUNNING=true
        fi
        if check_port 9156; then
            BACKEND_RUNNING=true
        fi
    else
        echo -e "${RED}❌ Cannot create tunnels without running services${NC}"
        exit 1
    fi
fi

# Create ngrok configuration
echo ""
echo "📝 Creating ngrok configuration..."

# Create ngrok config directory if it doesn't exist
mkdir -p ~/.ngrok2

# Parse command line arguments
TUNNEL_TYPE="both"
CUSTOM_DOMAIN=""
AUTH_PROTECTION=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --frontend-only)
            TUNNEL_TYPE="frontend"
            shift
            ;;
        --backend-only)
            TUNNEL_TYPE="backend"
            shift
            ;;
        --domain)
            CUSTOM_DOMAIN="$2"
            shift 2
            ;;
        --auth)
            AUTH_PROTECTION="$2"
            shift 2
            ;;
        -h|--help)
            echo ""
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --frontend-only    Tunnel frontend only (port 4156)"
            echo "  --backend-only     Tunnel backend only (port 9156)"
            echo "  --domain DOMAIN    Use custom domain (requires paid plan)"
            echo "  --auth USER:PASS   Add basic auth protection"
            echo "  -h, --help         Show this help"
            echo ""
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Start tunnels based on what's running and requested
echo ""
echo "🔗 Starting ngrok tunnels..."

# Create a temporary config file
TEMP_CONFIG=$(mktemp)
echo "version: '2'" > $TEMP_CONFIG
echo "authtoken_from_env: true" >> $TEMP_CONFIG
echo "tunnels:" >> $TEMP_CONFIG

TUNNELS_STARTED=""

if [ "$TUNNEL_TYPE" = "both" ] || [ "$TUNNEL_TYPE" = "frontend" ]; then
    if [ "$FRONTEND_RUNNING" = true ]; then
        echo "  bodyfit-frontend:" >> $TEMP_CONFIG
        echo "    addr: 4156" >> $TEMP_CONFIG
        echo "    proto: http" >> $TEMP_CONFIG
        if [ -n "$CUSTOM_DOMAIN" ]; then
            echo "    hostname: frontend.$CUSTOM_DOMAIN" >> $TEMP_CONFIG
        fi
        if [ -n "$AUTH_PROTECTION" ]; then
            echo "    auth: \"$AUTH_PROTECTION\"" >> $TEMP_CONFIG
        fi
        TUNNELS_STARTED="$TUNNELS_STARTED frontend"
    fi
fi

if [ "$TUNNEL_TYPE" = "both" ] || [ "$TUNNEL_TYPE" = "backend" ]; then
    if [ "$BACKEND_RUNNING" = true ]; then
        echo "  bodyfit-backend:" >> $TEMP_CONFIG
        echo "    addr: 9156" >> $TEMP_CONFIG
        echo "    proto: http" >> $TEMP_CONFIG
        if [ -n "$CUSTOM_DOMAIN" ]; then
            echo "    hostname: api.$CUSTOM_DOMAIN" >> $TEMP_CONFIG
        fi
        if [ -n "$AUTH_PROTECTION" ]; then
            echo "    auth: \"$AUTH_PROTECTION\"" >> $TEMP_CONFIG
        fi
        TUNNELS_STARTED="$TUNNELS_STARTED backend"
    fi
fi

if [ -z "$TUNNELS_STARTED" ]; then
    echo -e "${RED}❌ No tunnels to start${NC}"
    rm $TEMP_CONFIG
    exit 1
fi

echo ""
echo "🌍 Starting tunnels for:$TUNNELS_STARTED"

# Start ngrok with the configuration
echo ""
echo -e "${BLUE}🔄 Ngrok is starting... Press Ctrl+C to stop${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}🛑 Stopping ngrok tunnels...${NC}"
    rm -f $TEMP_CONFIG
    exit 0
}

trap cleanup INT TERM

# Start ngrok
ngrok start --config $TEMP_CONFIG $(echo $TUNNELS_STARTED | sed 's/frontend/bodyfit-frontend/g' | sed 's/backend/bodyfit-backend/g') &

# Wait a moment for ngrok to start
sleep 3

# Get tunnel URLs
echo -e "${GREEN}🎉 Tunnels active!${NC}"
echo ""

# Fetch tunnel info from ngrok API
if command -v curl &> /dev/null; then
    echo "📊 Tunnel Information:"
    echo "====================="
    
    # Wait a moment for tunnel to fully initialize
    sleep 2
    
    # Get tunnels info
    TUNNELS_INFO=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null || echo "{}")
    
    if command -v jq &> /dev/null; then
        # Parse with jq if available
        FRONTEND_URL=$(echo "$TUNNELS_INFO" | jq -r '.tunnels[] | select(.proto=="https") | .public_url' 2>/dev/null | head -1)
        
        if [ -n "$FRONTEND_URL" ] && [ "$FRONTEND_URL" != "null" ]; then
            echo -e "${GREEN}📱 Frontend (Main App): $FRONTEND_URL${NC}"
            echo ""
            echo -e "${BLUE}🔗 Share with testers:${NC}"
            echo "   $FRONTEND_URL"
            echo ""
            echo -e "${YELLOW}📋 Copy this message for testers:${NC}"
            echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            echo "🇳🇬 BodyFit Testing - Click to test the app:"
            echo "$FRONTEND_URL"
            echo ""
            echo "📱 Mobile users: Test camera functionality"
            echo "📞 Use +234 phone numbers for testing"
            echo "💰 Check pricing displays in Naira (₦)"
            echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            echo ""
        else
            echo "⏳ Tunnel starting... Check dashboard for URL"
        fi
    else
        echo "📱 Access ngrok dashboard: http://localhost:4040"
        echo "💡 Install jq for better tunnel info display: brew install jq"
    fi
    
    echo ""
    echo -e "${BLUE}🔗 Quick Commands:${NC}"
    echo "   Dashboard: http://localhost:4040"
    echo "   Get URL: curl -s http://localhost:4040/api/tunnels | jq -r '.tunnels[0].public_url'"
    echo "   Update CORS: Add tunnel URL to backend/.env CORS_ORIGINS"
fi

echo ""
echo -e "${BLUE}📊 Ngrok Web Interface: http://localhost:4040${NC}"
echo -e "${BLUE}🔍 View traffic, logs, and URLs in real-time${NC}"
echo ""
echo -e "${YELLOW}💡 Testing Tips:${NC}"
echo "• Share the frontend URL with testers"
echo "• Test on different devices and networks"  
echo "• Monitor traffic in ngrok dashboard"
echo "• Use mobile devices for camera testing"
echo ""
echo -e "${RED}🛑 Press Ctrl+C to stop tunnels${NC}"

# Wait for ngrok process
wait

# Cleanup
rm -f $TEMP_CONFIG