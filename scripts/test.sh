#!/bin/bash

# Run tests script
# Usage: ./scripts/test.sh

set -e

echo "🧪 Running Tests for AI Support Ticket System..."

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "📦 Creating virtual environment..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source backend/venv/bin/activate
fi

cd backend

# Run pytest with coverage
echo "🔬 Running pytest..."
pytest tests/ -v --cov=app --cov-report=term-missing

echo "✅ Tests completed!"
