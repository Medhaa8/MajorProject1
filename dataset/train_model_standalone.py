"""
Standalone ML Model Training Script
Trains the fake offer detection model without Flask dependencies
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, roc_auc_score
import warnings

warnings.filterwarnings('ignore')


def preprocess_texts(texts):
    """Basic text preprocessing"""
    preprocessed = []
    for text in texts:
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = ' '.join(text.split())
        preprocessed.append(text)
    return preprocessed


def train_model():
    """Train the ML model"""
    # Define paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(script_dir, 'fake_offers_dataset.csv')
    model_dir = os.path.join(os.path.dirname(script_dir), 'app', 'model')
    
    # Create model directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)
    
    print("\n" + "="*60)
    print("🤖 OfferShield AI - ML Model Training")
    print("="*60)
    
    # Load dataset
    print(f"\n📂 Loading dataset from: {dataset_path}")
    if not os.path.exists(dataset_path):
        print(f"ERROR: Dataset not found at {dataset_path}")
        print("Please run generate_dataset.py first")
        return False
    
    df = pd.read_csv(dataset_path)
    print(f"✓ Loaded {len(df)} samples")
    
    # Prepare data
    X = df['text'].values
    y = df['label'].values
    
    print(f"\n📊 Dataset Statistics:")
    print(f"  Total samples: {len(X)}")
    print(f"  Fake samples: {sum(y == 'Fake')}")
    print(f"  Real samples: {sum(y == 'Real')}")
    
    # Preprocess texts
    print(f"\n🔄 Preprocessing texts...")
    X_processed = preprocess_texts(X)
    
    # Split data
    print(f"✓ Splitting data: 80% train, 20% test")
    X_train, X_test, y_train, y_test = train_test_split(
        X_processed, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Vectorize texts
    print(f"\n🔧 Vectorizing texts with TF-IDF...")
    vectorizer = TfidfVectorizer(
        max_features=2000,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.8,
        sublinear_tf=True
    )
    
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    print(f"✓ Created {X_train_tfidf.shape[1]} TF-IDF features")
    
    # Train model
    print(f"\n🧠 Training Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train_tfidf, y_train)
    print(f"✓ Model trained successfully")
    
    # Evaluate model
    print(f"\n📈 Model Evaluation:")
    y_pred = model.predict(X_test_tfidf)
    y_pred_proba = model.predict_proba(X_test_tfidf)
    
    accuracy = accuracy_score(y_test, y_pred)
    print(f"  Accuracy: {accuracy:.2%}")
    
    # Calculate ROC-AUC
    try:
        # Convert predictions to binary format
        y_test_binary = (y_test == 'Fake').astype(int)
        roc_auc = roc_auc_score(y_test_binary, y_pred_proba[:, 1])
        print(f"  ROC-AUC Score: {roc_auc:.4f}")
    except:
        print(f"  ROC-AUC Score: N/A")
    
    # Classification report
    print(f"\n  Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save model
    print(f"\n💾 Saving model...")
    model_path = os.path.join(model_dir, 'fake_offer_model.pkl')
    vectorizer_path = os.path.join(model_dir, 'vectorizer.pkl')
    
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print(f"✓ Model saved to: {model_path}")
    
    with open(vectorizer_path, 'wb') as f:
        pickle.dump(vectorizer, f)
    print(f"✓ Vectorizer saved to: {vectorizer_path}")
    
    print(f"\n" + "="*60)
    print(f"✅ Training complete!")
    print(f"="*60 + "\n")
    
    return True


if __name__ == '__main__':
    success = train_model()
    if not success:
        exit(1)
