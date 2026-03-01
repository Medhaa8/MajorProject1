@echo off
REM OfferShield AI - Quick Start Script (Windows)

echo.
echo ╔════════════════════════════════════════════════════════════════════╗
echo ║                   OFFERSHIELD AI - QUICK START                    ║
echo ║                    Fake Job Offer Detection                        ║
echo ╚════════════════════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+
    echo.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✓ Python found

REM Create virtual environment
echo.
echo 📦 Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated

REM Install dependencies
echo.
echo 📦 Installing dependencies...
pip install -r requirements.txt
echo ✓ Dependencies installed

REM Download spaCy models
echo.
echo 📥 Downloading spaCy models...
python -m spacy download en_core_web_sm
echo ✓ spaCy models downloaded

REM Create .env file if it doesn't exist
if not exist .env (
    echo.
    echo ⚙️  Creating .env file...
    copy .env.example .env
    echo ✓ .env file created (please edit with your settings)
)

REM Generate dataset
echo.
echo 📊 Generating training dataset...
cd dataset
python generate_dataset.py
cd ..
echo ✓ Dataset generated

REM Train model
echo.
echo 🤖 Training ML model (this may take a minute)...
cd dataset
python train_model.py
cd ..
echo ✓ ML model trained and saved

REM Launch application
echo.
echo ════════════════════════════════════════════════════════════════════
echo 🚀 Starting OfferShield AI...
echo 📍 Open: http://localhost:5000
echo 🔑 Default Admin Password: admin123
echo.
echo Press CTRL+C to stop the server
echo ════════════════════════════════════════════════════════════════════
echo.

python run.py
pause
