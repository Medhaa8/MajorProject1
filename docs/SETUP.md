# OfferShield AI - Installation & Setup Guide

## Quick Start (5 Minutes)

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Generate Training Dataset
```bash
cd dataset
python generate_dataset.py
```

### 3. Train ML Model
```bash
python train_model.py
```

### 4. Run Application
```bash
cd ..
python run.py
```

Visit: **http://localhost:5000**

---

## Detailed Setup Instructions

### Windows Setup

#### Step 1: Install Python
- Download Python 3.9+ from [python.org](https://python.org)
- Add Python to PATH during installation

#### Step 2: Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt stopwords
```

#### Step 4: Configure Environment
```bash
copy .env.example .env
# Edit .env with your settings
```

#### Step 5: Generate Dataset & Train Model
```bash
cd dataset
python generate_dataset.py
python train_model.py
cd ..
```

#### Step 6: Run Application
```bash
python run.py
```

### macOS/Linux Setup

#### Step 1: Install Python & Package Manager
```bash
# macOS (via Homebrew)
brew install python3

# Linux (Debian/Ubuntu)
sudo apt-get install python3 python3-pip python3-venv
```

#### Step 2: Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt stopwords
```

#### Step 4: Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings (e.g., nano .env)
```

#### Step 5: Generate Dataset & Train Model
```bash
cd dataset
python generate_dataset.py
python train_model.py
cd ..
```

#### Step 6: Run Application
```bash
python run.py
```

---

## Docker Setup (Optional)

### Build Docker Image
```bash
docker build -t offershield-ai .
```

### Run Container
```bash
docker run -p 5000:5000 offershield-ai
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'flask'"
**Solution**: Make sure virtual environment is activated
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Issue: "Model files not found"
**Solution**: Train the model first
```bash
cd dataset
python train_model.py
cd ..
```

### Issue: "Port 5000 already in use"
**Solution**: Change port in .env or run on different port
```bash
flask run --port 5001
```

### Issue: spaCy download fails
**Solution**: Download manually
```bash
python -m spacy download en_core_web_sm
```

---

## System Requirements

| Component | Requirement |
|-----------|------------|
| OS | Windows 10+, macOS 10.14+, Linux |
| Python | 3.8+ |
| RAM | 2GB minimum, 4GB recommended |
| Disk Space | 500MB |
| Network | Internet connection for initial setup |

---

## Configuration Options

Edit `.env` file to customize:

```
# Server
HOST=0.0.0.0
PORT=5000
FLASK_ENV=development

# Model
MODEL_PATH=app/model/fake_offer_model.pkl
VECTORIZER_PATH=app/model/vectorizer.pkl

# Security
SECRET_KEY=your-secret-key-here
ADMIN_PASSWORD=admin123

# Database (optional)
DATABASE_URL=sqlite:///offershield.db
```

---

## Testing

### Run Unit Tests
```bash
pytest tests/ -v
```

### Test API Endpoint
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text":"Sample job offer...","source":"email"}'
```

---

## Production Deployment

### Prepare for Production
```bash
# Update .env
echo "FLASK_ENV=production" >> .env
echo "DEBUG=False" >> .env

# Install production server
pip install gunicorn
```

### Run with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app.app:app
```

### Deploy to Heroku
```bash
heroku login
heroku create your-app-name
git push heroku main
```

### Deploy to Render
1. Connect GitHub repository in Render dashboard
2. Set Build Command: `pip install -r requirements.txt && python dataset/train_model.py`
3. Set Start Command: `gunicorn app.app:app`

---

## File Structure After Setup

```
OffershieldAI/
├── venv/                          # Virtual environment
├── app/
│   ├── model/
│   │   ├── fake_offer_model.pkl  # ✓ Generated after training
│   │   └── vectorizer.pkl        # ✓ Generated after training
│   └── ...
├── dataset/
│   ├── fake_offers_dataset.csv   # ✓ Generated after generate_dataset.py
│   └── ...
├── .env                           # ✓ Created from template
└── ...
```

---

## Next Steps

After successful installation:

1. ✅ Access the application at http://localhost:5000
2. ✅ Test by analyzing sample job offers
3. ✅ Review logs for any errors
4. ✅ Configure admin panel (default: password is "admin123")
5. ✅ Customize settings in `app/config.py`
6. ✅ Deploy to production using your preferred platform

---

## Support

Need help? Check out:
- 📖 [README.md](README.md) - Full project documentation
- 🆘 [GitHub Issues](https://github.com/yourrepo/issues) - Report problems
- 📧 support@offershield.ai - Email support

---

**Last Updated**: February 2026 | Version 1.0.0
