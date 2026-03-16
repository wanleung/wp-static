#!/bin/bash

# Quick setup script for WordPress Static Blog Generator

echo "🚀 WordPress Static Blog Generator - Quick Setup"
echo "================================================"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python $PYTHON_VERSION"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Copy config if not exists
if [ ! -f "config.json" ]; then
    echo ""
    echo "📝 Creating config.json from example..."
    cp config.example.json config.json
    echo "⚠️  Please edit config.json with your WordPress database credentials"
    echo ""
    
    # Try to open config.json in default editor
    if command -v open &> /dev/null; then
        echo "Opening config.json for editing..."
        open config.json
    elif command -v xdg-open &> /dev/null; then
        xdg-open config.json
    fi
else
    echo "✓ config.json already exists"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit config.json with your WordPress database credentials"
echo "2. Run: python3 generate.py"
echo "3. Find your static blog in the public/ directory"
echo ""
