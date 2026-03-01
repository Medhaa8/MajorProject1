# OfferShield AI - Deployment Guide

## Quick Deploy to Popular Platforms

### 1. Heroku Deployment (5 minutes)

#### Prerequisites
- Heroku account (free tier available)
- Heroku CLI installed
- Git installed

#### Steps

```bash
# Login to Heroku
heroku login

# Create Heroku app
heroku create your-app-name

# Create necessary files
echo "web: gunicorn app.app:app" > Procfile
echo "python-3.9.16" > runtime.txt

# Add environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key-here
heroku config:set ADMIN_PASSWORD=choose_strong_password

# Train model locally first
python dataset/train_model.py

# Deploy
git add .
git commit -m "Initial deployment"
git push heroku main

# View logs
heroku logs --tail
```

**URL**: `https://your-app-name.herokuapp.com`

### 2. Render Deployment (5 minutes)

#### Prerequisites
- Render account (free tier available)
- GitHub repository

#### Steps

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Create Web Service on Render**
   - Go to https://render.com
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select your `OffershieldAI` repository

3. **Configure**
   - **Name**: offershield-ai
   - **Environment**: Python 3
   - **Build Command**: 
     ```
     pip install -r requirements.txt && python -m spacy download en_core_web_sm && cd dataset && python generate_dataset.py && python train_model.py && cd ..
     ```
   - **Start Command**: 
     ```
     gunicorn app.app:app
     ```

4. **Add Environment Variables**
   - Go to Environment tab
   - Add these variables:
     ```
     FLASK_ENV=production
     SECRET_KEY=your-secret-key
     ADMIN_PASSWORD=strong-password
     ```

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (2-3 minutes)

**URL**: Provided by Render after deployment

### 3. PythonAnywhere Deployment (10 minutes)

#### Prerequisites
- PythonAnywhere account (free tier available)
- Web app setup enabled

#### Steps

1. **Upload Files**
   - Go to Files section
   - Upload your project files
   - Or use `git clone` in bash console

2. **Create Virtual Environment**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.9 offershield
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

3. **Train Model**
   ```bash
   cd dataset
   python generate_dataset.py
   python train_model.py
   cd ..
   ```

4. **Configure WSGI**
   - Go to Web tab
   - Create new web app (Python 3.9)
   - Edit WSGI configuration file:
   ```python
   import sys
   path = '/home/yourusername/OffershieldAI'
   if path not in sys.path:
       sys.path.append(path)
   
   from app.app import app as application
   ```

5. **Set Static Files**
   - Static files: `/home/yourusername/OffershieldAI/app/static`
   - URL: `/static/`

6. **Configure Environment Variables**
   - Create `.env` file in your app directory
   - PythonAnywhere will load it automatically

**URL**: `https://yourusername.pythonanywhere.com`

### 4. DigitalOcean App Platform (10 minutes)

#### Prerequisites
- DigitalOcean account
- GitHub repository

#### Steps

1. **Create App**
   - Go to App Platform
   - Click "Create App"
   - Select your GitHub repository

2. **Configure**
   - **Buildpack**: Python
   - **Build Command**: 
     ```
     pip install -r requirements.txt && python -m spacy download en_core_web_sm && cd dataset && python generate_dataset.py && python train_model.py && cd ..
     ```
   - **Run Command**: 
     ```
     gunicorn app.app:app
     ```

3. **Environment Variables**
   ```
   FLASK_ENV=production
   SECRET_KEY=your-secret-key
   ADMIN_PASSWORD=strong-password
   ```

4. **Deploy**
   - Click "Create Resources" → "Deploy App"

**Cost**: $5/month minimum

### 5. AWS Elastic Beanstalk (15 minutes)

#### Prerequisites
- AWS account
- AWS CLI installed
- Elastic Beanstalk CLI (EB CLI)

#### Steps

```bash
# Initialize Elastic Beanstalk
eb init -p python-3.9 offershield
eb create offershield-env

# Configure environment variables
eb setenv FLASK_ENV=production SECRET_KEY=your-key ADMIN_PASSWORD=password

# Deploy
eb deploy

# View status
eb status
```

**Cost**: Variable (pay for resources used)

### 6. Google Cloud Run (12 minutes)

#### Prerequisites
- Google Cloud account
- gcloud CLI installed
- Docker knowledge (optional)

#### Steps

1. **Create Dockerfile** (app root directory)
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   COPY requirements.txt requirements.txt
   RUN pip install -r requirements.txt
   RUN python -m spacy download en_core_web_sm
   
   COPY . .
   
   RUN cd dataset && python generate_dataset.py && python train_model.py && cd ..
   
   ENV FLASK_ENV=production
   ENV PORT=8080
   
   CMD exec gunicorn --bind :$PORT app.app:app
   ```

2. **Deploy**
   ```bash
   gcloud init
   gcloud auth login
   gcloud run deploy offershield \
       --source . \
       --platform managed \
       --region us-central1 \
       --allow-unauthenticated
   ```

**Cost**: $0.40/million requests, ~$0.00/GB-second

### 7. Railway.app Deployment (3 minutes)

#### Prerequisites
- Railway account
- GitHub repository connected

#### Steps

1. Go to https://railway.app
2. Click "New Project"
3. Select "Deploy from GitHub"
4. Choose your repository
5. Configure variables:
   ```
   FLASK_ENV=production
   SECRET_KEY=your-secret-key
   ```
6. Railway auto-detects Python and deploys

**Cost**: $5/month free credits, then pay-as-you-go

---

## Self-Hosted Deployment

### Local Server (Linux/Ubuntu)

#### 1. Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.9 python3-pip python3-venv nginx -y

# Clone repository
git clone your-repo offershield
cd offershield
```

#### 2. Setup Application
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Generate dataset and train model
cd dataset
python generate_dataset.py
python train_model.py
cd ..
```

#### 3. Configure Systemd Service
```bash
sudo nano /etc/systemd/system/offershield.service
```

Add:
```ini
[Unit]
Description=OfferShield AI Flask Application
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/home/username/offershield
Environment="PATH=/home/username/offershield/venv/bin"
ExecStart=/home/username/offershield/venv/bin/gunicorn app.app:app --workers 4 --bind 0.0.0.0:5000

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable offershield
sudo systemctl start offershield
```

#### 4. Configure Nginx Reverse Proxy
```bash
sudo nano /etc/nginx/sites-available/offershield
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/offershield /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 5. SSL Certificate (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### Docker Deployment

#### 1. Create Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m spacy download en_core_web_sm

COPY . .

RUN cd dataset && python generate_dataset.py && python train_model.py && cd ..

ENV FLASK_ENV=production
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app.app:app"]
```

#### 2. Build and Run
```bash
# Build
docker build -t offershield:latest .

# Run
docker run -p 5000:5000 \
  -e FLASK_ENV=production \
  -e SECRET_KEY=your-secret-key \
  offershield:latest
```

#### 3. Docker Compose
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=your-secret-key
    volumes:
      - ./app/model:/app/app/model
    restart: always

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - web
```

Run with:
```bash
docker-compose up -d
```

---

## Monitoring & Maintenance

### Monitoring Tools

1. **Uptime Monitoring**
   ```bash
   # UptimeRobot (free)
   # New Monitor → HTTPS → Your-URL
   ```

2. **Performance Monitoring**
   ```bash
   # Application Insights (Azure)
   # New Relic (free tier)
   # DataDog (free tier)
   ```

3. **Error Tracking**
   ```bash
   # Sentry.io
   ```

### Backup Strategy

```bash
# Daily backup of model files
0 2 * * * tar -czf /backups/offershield-$(date +\%Y\%m\%d).tar.gz /app/app/model/

# Weekly backup of logs
0 3 * * 0 tar -czf /backups/logs-$(date +\%Y\%m\%d).tar.gz /app/logs/
```

### Update & Maintenance

```bash
# Monthly updates
pip install --upgrade -r requirements.txt

# Retrain model with new data
cd dataset
python generate_dataset.py
python train_model.py
cd ..

# Restart application
sudo systemctl restart offershield
```

---

## Performance Optimization Checklist

- [ ] Enable HTTPS/SSL
- [ ] Configure CDN for static files
- [ ] Enable gzip compression
- [ ] Configure caching headers
- [ ] Implement rate limiting
- [ ] Set up database indexing
- [ ] Enable logging and monitoring
- [ ] Configure auto-scaling
- [ ] Set up backup strategy
- [ ] Regular security updates

---

## Troubleshooting Deployment

### Issue: Module not found on deployment
```bash
# Solution: Ensure all dependencies in requirements.txt
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update dependencies"
```

### Issue: Model files too large
```bash
# Solution: Compress model files
tar -czf app/model/models.tar.gz app/model/*.pkl
# Extract on deployment
tar -xzf app/model/models.tar.gz
```

### Issue: Database connection errors
```bash
# Solution: Check connection string in .env
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

### Issue: High memory usage
```bash
# Solution: Reduce gunicorn workers
gunicorn -w 2 app.app:app  # Use 2 workers instead of 4
```

---

## Cost Comparison (Monthly)

| Platform | Cost | Best For |
|----------|------|----------|
| Heroku | $7-50 | Beginner-friendly |
| Render | $0-20 | Good free tier |
| PythonAnywhere | $5+ | Simple deployments |
| DigitalOcean | $5+ | Full control |
| AWS | $10-100+ | Production scale |
| Google Cloud Run | $0-30 | Serverless |
| Railway | $5+ | Minimal setup |

---

**Last Updated**: February 2026 | Version 1.0
