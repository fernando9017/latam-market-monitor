#!/bin/bash
# LatAm Market Monitor - Installation Script
# ProfeGDL for Shipyard

set -e

echo "🇲🇽 Installing LatAm Market Monitor..."
echo "====================================="

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python $PYTHON_VERSION detected"

# Install dependencies
echo "📦 Installing Python dependencies..."
if pip3 install -r requirements.txt; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data_snapshots
mkdir -p alerts
mkdir -p logs

# Copy environment template
if [ -f ".env.example" ] && [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Environment template created (.env)"
    echo "ℹ️  Edit .env file to add your API keys (optional)"
fi

# Test installation
echo "🧪 Testing installation..."
if python3 demo_mode.py > /dev/null 2>&1; then
    echo "✅ Installation test passed"
else
    echo "❌ Installation test failed"
    echo "ℹ️  Try running: python3 demo_mode.py"
    exit 1
fi

echo ""
echo "🎉 Installation complete!"
echo ""
echo "📖 Quick start:"
echo "   python3 demo_mode.py              # Run demo without API calls"
echo "   python3 main.py --mode summary    # Get current market summary"
echo "   python3 main.py --mode newsletter # Generate newsletter content"
echo ""
echo "📚 For more information, see README.md"
echo ""
echo "🦞 Built for Shipyard by ProfeGDL"