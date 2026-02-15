#!/bin/bash
# Setup script - Initial installation

set -e

echo "╔════════════════════════════════════════════╗"
echo "║   Accounting App - Installation Setup     ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "📋 Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || [ "$PYTHON_MAJOR" -eq 3 -a "$PYTHON_MINOR" -lt 9 ]; then
    echo "❌ Python 3.9+ required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✓ Python $PYTHON_VERSION found"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Removing old one..."
    rm -rf venv
fi

python3 -m venv venv
echo "✓ Virtual environment created"
echo ""

# Activate venv
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo "✓ Environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ Pip upgraded"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
echo "   This may take a few minutes..."
pip install -r requirements.txt --quiet
echo "✓ All dependencies installed"
echo ""

# Create .env file
echo "⚙️  Setting up configuration..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ .env file created"
else
    echo "✓ .env file already exists"
fi
echo ""

# Check PostgreSQL
echo "🗄️  Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "✓ PostgreSQL found"
    
    # Try to connect
    if psql -U postgres -c '\q' 2>/dev/null; then
        echo "✓ PostgreSQL is running"
    else
        echo "⚠️  PostgreSQL is installed but may not be running"
        echo "   Start it with: sudo service postgresql start"
    fi
else
    echo "⚠️  PostgreSQL not found"
    echo "   Install it with: sudo apt install postgresql postgresql-contrib"
fi
echo ""

# Setup database
echo "🔧 Setting up database..."
python scripts/setup_db.py
echo ""

# Summary
echo "╔════════════════════════════════════════════╗"
echo "║         Installation Complete! ✓           ║"
echo "╚════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo "1. Edit .env if you need to change database credentials"
echo "2. Run: ./start.sh"
echo "3. Import your CSV data from the Import page"
echo ""
echo "To start the app later, just run:"
echo "  ./start.sh"
echo ""
