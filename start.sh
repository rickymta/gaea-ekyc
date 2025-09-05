#!/bin/bash

# Gaea eKYC System Startup Script
echo "🛡️ Starting Gaea eKYC System..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv .venv"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Check if requirements are installed
echo "🔍 Checking dependencies..."
if ! pip freeze | grep -q "fastapi"; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Check environment variables
if [ ! -f ".env" ]; then
    echo "⚠️ No .env file found. Using defaults..."
    echo "📝 Consider copying .env.example to .env and configuring your settings"
fi

# Start the server
echo "🚀 Starting server..."
uvicorn src.presentation.main:app --reload --host 127.0.0.1 --port 8000

echo "✅ Server started successfully!"
echo "📖 API Documentation: http://127.0.0.1:8000/docs"
echo "🔄 ReDoc: http://127.0.0.1:8000/redoc"
