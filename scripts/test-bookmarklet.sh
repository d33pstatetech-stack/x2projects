#!/bin/bash
WEBHOOK_URL="${1:-http://localhost:8000/receive}"
echo "Testing bookmarklet against: $WEBHOOK_URL"

if ! curl -s "$WEBHOOK_URL/health" > /dev/null; then
    echo "Starting webhook..."
    cd "$(dirname "$0")/../webhook"
    python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
    WEBHOOK_PID=$!
    sleep 3
fi

echo "Webhook is running. Open bookmarklet/test-cookies.html in Firefox Android to test."
