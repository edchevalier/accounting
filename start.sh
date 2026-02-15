#!/bin/bash
# Quick start script with venv

set -e

echo "================================"
echo "Accounting App - Quick Start"
echo "================================"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
    echo ""
    
    echo "Installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""
else
    echo "Virtual environment found"
    source venv/bin/activate
    echo "✓ Environment activated"
    echo ""
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env created (edit if needed)"
    echo ""
fi

# Check if database is set up
echo "Checking database setup..."
python scripts/setup_db.py

echo ""
echo "================================"
echo "Starting Streamlit app..."
echo "================================"
echo ""

streamlit run src/ui/Home.py
