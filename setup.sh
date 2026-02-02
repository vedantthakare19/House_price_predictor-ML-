#!/bin/bash

# Real Estate Price Prediction API - Setup and Run Script

echo "=============================================================================="
echo "Real Estate Price Prediction API - Setup Script"
echo "=============================================================================="
echo ""

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python installation
echo "📋 Checking prerequisites..."
if ! command_exists python3; then
    echo "❌ Error: Python 3 is not installed"
    exit 1
fi
echo "✓ Python 3 is installed"

# Check pip
if ! command_exists pip3; then
    echo "❌ Error: pip is not installed"
    exit 1
fi
echo "✓ pip is installed"

# Create virtual environment
echo ""
echo "🔧 Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "🔄 Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Error installing dependencies"
    exit 1
fi

# Check if model exists
echo ""
echo "🤖 Checking for trained model..."
if [ ! -f "xgboost_model.pkl" ] || [ ! -f "scaler.pkl" ] || [ ! -f "feature_columns.pkl" ]; then
    echo "⚠️  Model artifacts not found"
    
    # Check if data file exists
    if [ ! -f "Case Study 1 Data.xlsx" ]; then
        echo "❌ Error: Case Study 1 Data.xlsx not found"
        echo "   Please place the data file in the current directory and run again"
        exit 1
    fi
    
    echo "🔧 Training model (this may take a few minutes)..."
    python train_model.py
    
    if [ $? -eq 0 ]; then
        echo "✓ Model trained successfully"
    else
        echo "❌ Error training model"
        exit 1
    fi
else
    echo "✓ Model artifacts found"
fi

# Display information
echo ""
echo "=============================================================================="
echo "Setup Complete! 🎉"
echo "=============================================================================="
echo ""
echo "The API is ready to run. You can start it with one of these commands:"
echo ""
echo "Development mode (with auto-reload):"
echo "  uvicorn app:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "Production mode (4 workers for multi-core processing):"
echo "  uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4"
echo ""
echo "After starting the API, you can:"
echo "  - Access the API at: http://localhost:8000"
echo "  - View interactive docs at: http://localhost:8000/docs"
echo "  - Test the API by running: python test_api.py"
echo ""
echo "For Docker deployment, run:"
echo "  docker build -t real-estate-api ."
echo "  docker run -p 8000:8000 real-estate-api"
echo ""
echo "=============================================================================="
