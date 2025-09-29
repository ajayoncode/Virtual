#!/bin/bash

# FastAPI File Manager Startup Script

echo "🚀 Starting FastAPI File Manager..."
echo "📁 Current directory: $(pwd)"
echo "🔧 Installing dependencies..."

# Install dependencies
pip install -r requirements.txt

echo "✅ Dependencies installed!"
echo ""
echo "🌐 Starting server..."
echo "📱 Open your browser to: http://localhost:8000"
echo "🔗 API documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the FastAPI server with reload for development
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
