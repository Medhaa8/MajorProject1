#!/bin/bash
# OfferShield AI - Quick Start Script (Linux/macOS)

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                   OFFERSHIELD AI - QUICK START                    ║"
echo "║                    Fake Job Offer Detection                        ║"
echo "╚════════════════════════════════════════════════════════════════════╝"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+"
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Download spaCy models
echo ""
echo "📥 Downloading spaCy models..."
python3 -m spacy download en_core_web_sm
echo "✓ spaCy models downloaded"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created (please edit with your settings)"
fi

# Generate dataset
echo ""
echo "📊 Generating training dataset..."
cd dataset
python3 generate_dataset.py
cd ..
echo "✓ Dataset generated"

# Train model
echo ""
echo "🤖 Training ML model (this may take a minute)..."
cd dataset
python3 train_model.py
cd ..
echo "✓ ML model trained and saved"

# Launch application
echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "🚀 Starting OfferShield AI..."
echo "📍 Open: http://localhost:5000"
echo "🔑 Default Admin Password: admin123"
echo ""
echo "Press CTRL+C to stop the server"
echo "════════════════════════════════════════════════════════════════════"
echo ""

python3 run.py
