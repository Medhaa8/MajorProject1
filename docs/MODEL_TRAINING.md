# OfferShield AI - Model Training Guide

## Overview

This guide explains how to train and improve the ML model for detecting fake job offers.

## Model Architecture

### Algorithm: Random Forest Classifier
- **Base Estimators**: 100 decision trees
- **Max Depth**: 15
- **Min Samples Split**: 5
- **Class Balancing**: Balanced (automatic weight adjustment)

### Feature Engineering

#### Text Vectorization
- **Method**: TF-IDF (Term Frequency-Inverse Document Frequency)
- **Max Features**: 2000 most important features
- **N-grams**: Unigrams (1-word) and Bigrams (2-word combinations)
- **Min Document Frequency**: 2 (must appear in at least 2 documents)
- **Max Document Frequency**: 0.8 (ignore if in >80% of documents)

#### Preprocessing Steps
```python
1. Lowercase conversion
2. URL removal
3. Email removal
4. Special character removal
5. Whitespace normalization
6. Tokenization
7. Stopword removal
8. Token length filtering (>2 chars)
```

---

## Dataset Preparation

### Dataset Format (CSV)

```csv
text,label,is_fake,has_payment_request,has_urgency,has_url_shortener,has_free_email
"Job offer text here...",Fake,1,1,1,0,1
"Real job offer...",Real,0,0,0,0,0
```

### Columns
- **text**: The job offer message (required)
- **label**: "Fake" or "Real" (required)
- **is_fake**: 1 for fake, 0 for real (required for training)
- Additional columns for feature analysis

### Generating Synthetic Dataset

```bash
cd dataset
python generate_dataset.py
```

This creates `fake_offers_dataset.csv` with:
- 120 synthetic fake offers
- 120 synthetic real offers
- Realistic variations in language and patterns

### Creating Custom Dataset

For better accuracy, collect real-world examples:

1. **Gather Data**
   - Collect actual fake job offer emails
   - Collect legitimate job offer emails
   - Get from security databases (kaggle.com, UC Irvine ML repo)

2. **Label Data**
   - Create CSV with text and label columns
   - Ensure balanced dataset (roughly 50/50 fake/real)
   - Quality over quantity (200+ good examples > 1000 poor examples)

3. **Data Validation**
   - Remove duplicates
   - Fix encoding issues (UTF-8)
   - Ensure consistent labels ("Fake"/"Real")

---

## Training the Model

### Quick Start

```bash
python dataset/train_model.py
```

### Custom Training

```python
from dataset.train_model import FakeOfferDetectionModel

# Load data
import pandas as pd
df = pd.read_csv('your_dataset.csv')
X = df['text'].values
y = df['is_fake'].values

# Create and train model
model = FakeOfferDetectionModel(model_type='random_forest')
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model.fit(X_train, y_train)
metrics = model.evaluate(X_test, y_test)

# Save
model.save('app/model/fake_offer_model.pkl', 'app/model/vectorizer.pkl')
```

### Training Parameters

Edit `dataset/train_model.py` to customize:

```python
# Model parameters
RandomForestClassifier(
    n_estimators=100,      # More trees = better but slower
    max_depth=15,          # Deeper = better fit but risks overfitting
    min_samples_split=5,   # Minimum samples to split node
    min_samples_leaf=2,    # Minimum samples in leaf
    random_state=42,       # For reproducibility
    class_weight='balanced' # Handle imbalanced data
)

# Feature parameters
TfidfVectorizer(
    max_features=2000,     # Number of features
    ngram_range=(1, 2),    # Unigrams + Bigrams
    min_df=2,              # Minimum document frequency
    max_df=0.8,            # Maximum document frequency
    sublinear_tf=True      # Sublinear frequency scaling
)
```

---

## Model Evaluation

### Evaluation Metrics

After training, you'll see:

```
Accuracy: 0.95-0.98
  - Overall correctness of predictions
  - Higher is better (target: >95%)

ROC-AUC Score: 0.95-0.99
  - Area under ROC curve
  - Measures true positive vs false positive trade-off
  - Higher is better (target: >0.95)

Precision (Fake Class):
  - Of positive predictions, how many are correct?
  - Important to minimize false alarms

Recall (Fake Class):
  - Of actual fakes, how many did we catch?
  - Important to not miss real scams

F1 Score:
  - Harmonic mean of precision & recall
  - Good overall metric when both matter
```

### Sample Output

```
==================================================
MODEL EVALUATION RESULTS
==================================================
Accuracy: 0.9792
ROC-AUC Score: 0.9865

Classification Report:
              precision    recall  f1-score   support
        Real       0.98      0.97      0.98        24
        Fake       0.98      0.99      0.98        24
    accuracy                           0.98        48
   macro avg       0.98      0.98      0.98        48
weighted avg       0.98      0.98      0.98        48

Confusion Matrix:
[[23  1]
 [ 0 24]]
==================================================
```

---

## Hyperparameter Tuning

### Grid Search for Optimization

```python
from sklearn.model_selection import GridSearchCV
from sklearn.ensemble import RandomForestClassifier

param_grid = {
    'n_estimators': [50, 100, 200],
    'max_depth': [10, 15, 20],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4],
}

rf = RandomForestClassifier()
grid_search = GridSearchCV(rf, param_grid, cv=5, n_jobs=-1)
grid_search.fit(X_train, y_train)

print("Best parameters:", grid_search.best_params_)
print("Best score:", grid_search.best_score_)
```

### Tuning Tips

| Parameter | Effect | Tuning Strategy |
|-----------|--------|-----------------|
| **n_estimators** | More trees = better (but slower) | Start at 100, increase if underfitting |
| **max_depth** | Deeper = better fit but overfitting | Start at 15, adjust based on validation |
| **min_samples_split** | Higher = simpler tree, less overfitting | Use 5-10 for balanced results |
| **min_samples_leaf** | Minimum samples in leaf node | Use 2-5 to prevent overfitting |

---

## Handling Common Issues

### Issue: Low Accuracy (< 90%)

**Causes**: Poor data quality, insufficient training data, incorrect labels

**Solutions**:
```python
1. Check data quality
   - Remove duplicates
   - Fix encoding issues
   - Ensure consistent labels

2. Increase training data
   - Collect more real-world examples
   - Use data augmentation (paraphrasing)
   - Balance dataset (equal fake/real)

3. Improve features
   - Add custom features (payment keywords, urgency)
   - Adjust TF-IDF parameters
   - Use higher n-grams (up to 3)

4. Change model
   - Try XGBoost or LightGBM
   - Increase ensemble size
   - Use ensemble of multiple models
```

### Issue: Overfitting (High train accuracy, Low test accuracy)

**Solutions**:
```python
1. Increase max_depth
   model = RandomForestClassifier(max_depth=10)  # Reduce complexity

2. Increase min_samples_split
   model = RandomForestClassifier(min_samples_split=10)

3. Add more training data
   - More diverse examples help generalization

4. Use cross-validation
   - Better estimate of real-world performance
```

### Issue: Underfitting (Low accuracy on both train and test)

**Solutions**:
```python
1. Decrease max_depth
   model = RandomForestClassifier(max_depth=20)  # Increase complexity

2. Decrease min_samples_split
   model = RandomForestClassifier(min_samples_split=2)

3. Add more features
   - Use higher max_features in TfidfVectorizer
   - Add custom linguistic features

4. Use different model
   - Try Gradient Boosting
   - Try SVM with kernel methods
```

---

## Continuous Model Improvement

### Feedback Loop
```
Deploy Model
    ↓
Collect User Feedback
    ↓
Identify Misclassifications
    ↓
Add New Training Data
    ↓
Retrain Model
    ↓
Evaluate Improvements
    ↓
Deploy Updated Model
```

### Monitoring Model Performance

```python
# Track metrics over time
import json
from datetime import datetime

metrics = {
    'timestamp': datetime.now().isoformat(),
    'accuracy': 0.98,
    'precision': 0.98,
    'recall': 0.99,
    'f1_score': 0.98,
    'training_samples': 240,
}

with open('metrics_log.json', 'a') as f:
    f.write(json.dumps(metrics) + '\n')
```

### Detecting Model Drift

Model performance degrades over time as scam patterns evolve. Monitor:

```python
# Check accuracy monthly
def check_model_drift(current_accuracy, baseline_accuracy=0.98):
    drift = baseline_accuracy - current_accuracy
    if drift > 0.05:
        print("⚠️ Model drift detected! Accuracy dropped 5%+")
        print("Action: Retrain with new data")
        return True
    return False
```

---

## Advanced Techniques

### 1. Feature Engineering

Add custom features for better prediction:

```python
def extract_advanced_features(text):
    features = {
        'avg_word_length': calculate_avg_word_length(text),
        'has_exclamation': '!' in text,
        'has_urgency': any(w in text.lower() for w in ['urgent', 'asap']),
        'has_payment': any(w in text.lower() for w in ['pay', 'fee']),
        'has_credentials': any(w in text.lower() for w in ['password', 'otp']),
        'sentence_count': text.count('.'),
        'avg_sentence_length': len(text.split()) / max(text.count('.'), 1),
    }
    return features
```

### 2. Ensemble Methods

Combine multiple models for better accuracy:

```python
from sklearn.ensemble import VotingClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

rf = RandomForestClassifier(n_estimators=100)
xgb = XGBClassifier(n_estimators=100)
svm = SVC(kernel='rbf', probability=True)

ensemble = VotingClassifier(
    estimators=[('rf', rf), ('xgb', xgb), ('svm', svm)],
    voting='soft'
)

ensemble.fit(X_train, y_train)
```

### 3. Cross-Validation

Better evaluation methodology:

```python
from sklearn.model_selection import cross_val_score

scores = cross_val_score(model, X, y, cv=5, scoring='accuracy')
print(f"Cross-validation scores: {scores}")
print(f"Mean accuracy: {scores.mean():.2f} (+/- {scores.std():.2f})")
```

---

## Production Checklist

Before deploying updated model:

- [ ] Train on complete dataset (80% train, 20% test)
- [ ] Validate accuracy > 95%
- [ ] Check precision & recall are balanced
- [ ] Test with real-world examples
- [ ] Verify model file size < 100MB
- [ ] Update model pickling version
- [ ] Backup old model before deploying
- [ ] Monitor performance after deployment
- [ ] Set up retraining schedule (monthly/quarterly)

---

## Resources

### Official Documentation
- [scikit-learn RandomForest](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [TF-IDF Vectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)

### Datasets for Training
- [Kaggle Spam/Phishing Datasets](https://kaggle.com)
- [UC Irvine ML Repository](https://archive.ics.uci.edu)
- [GitHub Phishing Datasets](https://github.com)

### Articles & Papers
- "Random Forests" - Breiman, L. (2001)
- "TF-IDF vs Word2Vec for Text Classification" - IEEE Papers
- "Phishing Detection using ML" - Research Papers

---

**Last Updated**: February 2026 | Model Version: 1.0
