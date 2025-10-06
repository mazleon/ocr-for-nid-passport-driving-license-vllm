#!/bin/bash
# Quick load test script for Unix/Linux/Mac

echo "🚀 Starting Quick Load Test"
echo "=============================="

# Check if API is running
echo "Checking API health..."
curl -s http://localhost:8000/api/v1/health | python -m json.tool

if [ $? -ne 0 ]; then
    echo "❌ API is not running. Please start it first:"
    echo "   uvicorn app.main:app --host 0.0.0.0 --port 8000"
    exit 1
fi

echo ""
echo "✅ API is running"
echo ""

# Run quick load test
echo "Running load test with 20 users for 3 minutes..."
locust -f tests/locustfile.py \
    --host=http://localhost:8000 \
    --users 20 \
    --spawn-rate 5 \
    --run-time 3m \
    --headless \
    --html=reports/quick_test_$(date +%Y%m%d_%H%M%S).html \
    --csv=reports/quick_test_$(date +%Y%m%d_%H%M%S)

echo ""
echo "✅ Test completed! Check reports/ directory for results."
