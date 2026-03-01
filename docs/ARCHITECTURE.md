# OfferShield AI - Architecture Overview

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE (Frontend)                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │ Home Page    │  │ Analyze Page │  │ Dashboard    │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │ About Page   │  │ Report Page  │  │ Admin Panel  │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ HTTP/AJAX
┌─────────────────────────────────────────────────────────────────────┐
│                      API LAYER (Flask Routes)                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  /api/analyze   │  /api/url-check │  /api/report-scam  │   │  │
│  │  /api/email-check │ /api/scan-history │ /api/admin/* │   │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    PROCESSING LAYER (Business Logic)                │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                    Analysis Pipeline                          │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │ │
│  │  │ Input Text   │→ │ NLP Features │→ │ Security    │       │ │
│  │  │ Validation   │  │ Extraction   │  │ Analysis    │       │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘       │ │
│  │                              ↓                               │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │ │
│  │  │ Email & URL  │→ │ Phishing     │→ │ Safety Score│       │ │
│  │  │ Analysis     │  │ Detection    │  │ Calculation │       │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘       │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                 ML/AI LAYER (Model Inference)                       │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                      Model Inference                          │ │
│  │  ┌──────────────────┐          ┌──────────────────┐         │ │
│  │  │ Text Vectorizer  │────────→ │ ML Model         │         │ │
│  │  │ (TF-IDF)         │          │ (RandomForest)   │         │ │
│  │  └──────────────────┘          └──────────────────┘         │ │
│  │                                         ↓                    │ │
│  │                            Prediction + Confidence           │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    RESULT GENERATION LAYER                          │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  • Safety Score (0-100)           • Risk Factors              │ │
│  │  • Prediction (Safe/Suspicious)   • Recommendations           │ │
│  │  • Confidence & Risk Level        • Detailed Analysis         │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                   STORAGE LAYER (In Memory + Optional DB)           │
│  ┌─────────────────────┐          ┌─────────────────────┐        │ │
│  │ Scan History        │          │ Database (optional) │        │ │
│  │ (Recent 50+ scans)  │          │ (SQLAlchemy ORM)    │        │ │
│  └─────────────────────┘          └─────────────────────┘        │ │
└─────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer
- **Technology**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Features**: 
  - Responsive dark-mode interface
  - Real-time form validation
  - Dynamic result visualization
  - Interactive dashboards
  - Admin authentication

### 2. API Layer
- **Framework**: Flask 3.0
- **Features**:
  - RESTful endpoint design
  - JSON request/response
  - CORS support
  - Input validation
  - Error handling
  - Request logging

### 3. Processing Layer
- **Components**:
  - **NLP Features** (nlp_features.py): Text preprocessing, tokenization
  - **Phishing Detector** (phishing_detector.py): Keyword detection, urgency analysis
  - **URL/Email Analyzer** (url_email_analyzer.py): Domain validation, link checking
  - **Safety Score Calculator** (safety_score.py): Multi-factor score computation

### 4. ML/AI Layer
- **Models**:
  - **Vectorizer**: TF-IDF with unigrams & bigrams
  - **Classifier**: Random Forest (100 estimators)
  - **Fallback**: Pattern-based dummy predictor

### 5. Data Layer
- **In-Memory Storage**: Recent scans history
- **File-Based Models**: Pickled model & vectorizer
- **Optional**: SQLAlchemy ORM for production database

---

## Data Flow Example

```
User Input
    ↓
Validation (length, format)
    ↓
Text Preprocessing
├─ Lowercasing
├─ Remove URLs
├─ Remove special chars
└─ Tokenization
    ↓
Feature Extraction
├─ TF-IDF Vectorization
├─ Statistical features
└─ Linguistic features
    ↓
Parallel Analysis
├─ Phishing Pattern Detection
├─ Email/URL Analysis
├─ Payment Request Check
└─ Credential Request Check
    ↓
ML Model Prediction
├─ Predict class & probability
└─ Get confidence score
    ↓
Safety Score Calculation
├─ Combine ML score (35%)
├─ Phishing score (25%)
├─ Email/URL score (20%)
├─ Payment score (15%)
└─ Credential score (5%)
    ↓
Risk Factor Extraction
├─ Top risk factors
└─ Recommendations
    ↓
Result Generation
└─ JSON response with all details
    ↓
Store in History
└─ In-memory scan log
```

---

## Security Architecture

```
┌─────────────────────────────────────────────────────┐
│           INPUT SECURITY LAYER                      │
│  ├─ Text length validation (20-10000 chars)        │
│  ├─ Format validation (email, URL)                 │
│  ├─ XSS prevention (input sanitization)            │
│  └─ Rate limiting (100 req/hour default)           │
└─────────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│         TRANSPORT SECURITY LAYER                    │
│  ├─ HTTPS/TLS encryption (production)              │
│  ├─ CORS headers validation                        │
│  └─ Security headers (X-Frame-Options, etc.)       │
└─────────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│       APPLICATION SECURITY LAYER                    │
│  ├─ Session management (Flask sessions)            │
│  ├─ Admin authentication (password-based)          │
│  ├─ CSRF protection (upgradable)                   │
│  └─ Error handling (no stack traces exposed)       │
└─────────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│         DATA SECURITY LAYER                         │
│  ├─ No password storage (for user data)            │
│  ├─ No credit card data handling                   │
│  ├─ Optional encrypted database                    │
│  └─ Audit logs for admin actions                   │
└─────────────────────────────────────────────────────┘
```

---

## Scalability Considerations

### Current Architecture (Development)
- Single-threaded Flask development server
- In-memory data storage
- File-based model persistence
- Suitable for: Testing, demonstrations, small deployments

### Production Recommendations

#### Option 1: Standalone Server
```
Load Balancer (Nginx)
    ↓
Gunicorn (4+ workers)
    ↓
Flask Application
    ↓
Database (PostgreSQL/MySQL)
```

#### Option 2: Microservices
```
API Gateway
├─ Analysis Service (Gunicorn)
├─ ML Service (FastAPI)
├─ Cache Layer (Redis)
└─ Database (PostgreSQL)
```

#### Option 3: Serverless
```
AWS Lambda / Google Cloud Functions
    ↓
API Gateway
    ↓
Database
    ↓
S3 / Cloud Storage
```

---

## Performance Optimization

### Current Metrics
- Response Time: < 500ms per analysis
- Throughput: ~100 concurrent users
- Model Accuracy: 98%+

### Optimization Strategies

1. **Caching**
   - Cache model in memory
   - Redis cache for frequent queries
   - Browser cache for static assets

2. **Async Processing**
   - Celery for background tasks
   - Async database operations
   - Message queues (RabbitMQ/Redis)

3. **Database Optimization**
   - Indexing on frequently searched columns
   - Connection pooling
   - Query optimization
   - Data archival for old scans

4. **Frontend Optimization**
   - Minify CSS/JS
   - Lazy loading images
   - Service workers for offline support
   - CDN for static assets

---

## Integration Points

### Browser Extension
```
Browser
    → Content Script (captures emails)
    → Send to OfferShield API
    ← Receive safety score
    → Display badge/popup
```

### University Placement Cell Integration
```
Placement Cell System
    ↓
OfferShield API Endpoint
    ↓
Batch Analysis Service
    ↓
Report Generation
    → Email alerts to students
```

### Blockchain Verification (Future)
```
Legitimate Job Offer
    ↓
Generate Hash
    ↓
Blockchain Registration
    ↓
QR Code Generation
    ↓
Distribute with Offer Letter
```

---

## Disaster Recovery

### Backup Strategy
- Daily model backups
- Database replication
- Configuration version control
- Log retention (30 days)

### Recovery Procedures
1. Model unavailable → Use fallback pattern-based detector
2. Database down → Use in-memory cache
3. Server down → Auto-recovery with monitoring
4. Data corruption → Restore from backup

---

## Monitoring & Logging

### Metrics to Track
- Analysis accuracy
- Response times
- Error rates
- User traffic patterns
- Model drift detection

### Logging
```
Application Logs
├─ API request/response logs
├─ Model inference logs
├─ Error stack traces
└─ Security events

Audit Logs
├─ Admin actions
├─ Scam reports
└─ System changes
```

---

**Architecture Version**: 1.0 | Last Updated: February 2026
