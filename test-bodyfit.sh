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
