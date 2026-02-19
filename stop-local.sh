#!/bin/bash

# Local Development Stop Script
# Usage: ./stop-local.sh

set -e

echo "🛑 Stopping Local Development Environment..."
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose is not installed."
    exit 1
fi

# Stop services
docker-compose -f docker-compose.local.yml down

echo ""
echo "✅ All services stopped!"
echo ""
echo "💡 To start again, run: ./start-local.sh"
echo ""
