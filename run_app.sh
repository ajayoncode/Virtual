#!/bin/bash

# File Manager App Startup Script

echo "🚀 Starting File Manager App..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install/upgrade streamlit if needed
echo "📥 Installing dependencies..."
pip install -q streamlit

# Run the app
echo "🌐 Starting Streamlit app..."
echo "📍 The app will open at: http://localhost:8501"
echo "💡 Press Ctrl+C to stop the app"
echo ""

streamlit run file_manager_app.py
