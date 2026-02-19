#!/bin/bash

# Local Development Startup Script
# Usage: ./start-local.sh

set -e

echo "🚀 Starting Local Development Environment..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose is not installed."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Start services
echo "📦 Starting services (PostgreSQL, Kafka, Redis)..."
docker-compose -f docker-compose.local.yml up -d

echo ""
echo "⏳ Waiting for services to be ready..."

# Wait for PostgreSQL
echo -n "🐘 Waiting for PostgreSQL"
for i in {1..30}; do
    if docker exec todo-postgres pg_isready -U postgres > /dev/null 2>&1; then
        echo " ✅"
        break
    fi
    echo -n "."
    sleep 1
done

# Wait for Kafka
echo -n "📦 Waiting for Kafka"
for i in {1..30}; do
    if docker exec todo-kafka kafka-topics --bootstrap-server localhost:9092 --list > /dev/null 2>&1; then
        echo " ✅"
        break
    fi
    echo -n "."
    sleep 1
done

# Wait for Redis
echo -n "🔴 Waiting for Redis"
for i in {1..30}; do
    if docker exec todo-redis redis-cli ping > /dev/null 2>&1; then
        echo " ✅"
        break
    fi
    echo -n "."
    sleep 1
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ All services are ready!"
echo ""
echo "📊 Service Status:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
docker-compose -f docker-compose.local.yml ps

echo ""
echo "🔗 Connection Details:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  PostgreSQL:  localhost:5432"
echo "  Kafka:       localhost:9092"
echo "  Redis:       localhost:6379"
echo ""
echo "🌐 UI Tools (if started with --with-ui):"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Kafka UI:    http://localhost:8080"
echo "  Redis UI:    http://localhost:8081"
echo ""
echo "📝 Useful Commands:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  View logs:        docker-compose -f docker-compose.local.yml logs -f"
echo "  Stop services:    docker-compose -f docker-compose.local.yml down"
echo "  Restart:          docker-compose -f docker-compose.local.yml restart"
echo "  With UI tools:    docker-compose -f docker-compose.local.yml --profile ui up -d"
echo ""
echo "🎯 Next Steps:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  1. Run backend:  cd backend && uvicorn src.main:app --reload"
echo "  2. Run frontend: cd frontend && npm run dev"
echo ""
