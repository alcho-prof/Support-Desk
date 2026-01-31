#!/bin/bash

# Development startup script
# Usage: ./scripts/dev.sh

set -e

echo "🚀 Starting AI Support Ticket System in Development Mode..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop."
    exit 1
fi

# Start database services
echo "📦 Starting database services (MySQL, Redis, ChromaDB)..."
docker-compose up -d mysql redis chromadb

# Wait for MySQL to be ready
echo "⏳ Waiting for MySQL to be ready..."
until docker-compose exec -T mysql mysqladmin ping -h localhost -u root -prootpassword --silent; do
    sleep 2
done
echo "✅ MySQL is ready!"

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "📦 Creating virtual environment..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
else
    source backend/venv/bin/activate
fi

# Copy .env if not exists
if [ ! -f "backend/.env" ]; then
    echo "📝 Creating .env file from template..."
    cp backend/.env.example backend/.env
fi

# Start FastAPI server
echo "🚀 Starting FastAPI server..."
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
