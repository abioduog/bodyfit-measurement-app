#!/bin/bash

# BodyFit Measurement App - Stop Script

echo "🛑 Stopping BodyFit - Nigerian Body Measurement Platform"
echo "==============================================="

# Stop all containers
echo "🔄 Stopping Docker containers..."
docker-compose down

# Show cleanup options
echo ""
echo "🧹 Cleanup Options:"
echo "   To remove all data: docker-compose down -v"
echo "   To remove images: docker-compose down --rmi all"
echo "   To full cleanup: docker system prune"
echo ""

# Check if containers are stopped
if [ "$(docker-compose ps -q)" ]; then
    echo "⚠️  Some containers may still be running:"
    docker-compose ps
else
    echo "✅ All BodyFit containers have been stopped."
fi

echo ""
echo "📊 Port Status (should be free now):"
echo "   7234 (Database): $(nc -z localhost 7234 && echo 'Still occupied' || echo 'Free')"
echo "   5847 (Redis): $(nc -z localhost 5847 && echo 'Still occupied' || echo 'Free')"
echo "   9156 (Backend): $(nc -z localhost 9156 && echo 'Still occupied' || echo 'Free')"
echo "   4156 (Frontend): $(nc -z localhost 4156 && echo 'Still occupied' || echo 'Free')"
echo "   8247 (Nginx): $(nc -z localhost 8247 && echo 'Still occupied' || echo 'Free')"
echo ""
echo "✅ BodyFit has been stopped. Run './start-bodyfit.sh' to restart."