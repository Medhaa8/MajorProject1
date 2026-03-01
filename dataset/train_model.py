"""
ML Model Training Script
Trains the fake offer detection model using scikit-learn
"""

import os
import sys
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_auc_score
import warnings

warnings.filterwarnings('ignore')

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils.nlp_features import TextPreprocessor, FeatureExtractor


class FakeOfferDetectionModel:
    """
    ML Model for detecting fake job/internship offers
    Uses TF-IDF + Random Forest/Logistic Regression
    """
    
    def __init__(self, model_type='random_forest'):
        """
        Initialize model
        model_type: 'random_forest' or 'logistic_regression'
        """
        self.vectorizer = None
        self.model = None
        self.preprocessor = TextPreprocessor()
        self.model_type = model_type
        
        if model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )
        else:  # logistic_regression
            self.model = LogisticRegression(
                max_iter=1000,
                random_state=42,
                class_weight='balanced'
            )
    
    def preprocess_texts(self, texts):
        """Preprocess multiple texts"""
        return [' '.join(self.preprocessor.preprocess(text)) for text in texts]
    
    def fit(self, X_train, y_train):
        """Train the model"""
        print("🔄 Preprocessing training texts...")
        X_train_processed = self.preprocess_texts(X_train)
        
        print("🔄 Vectorizing texts (TF-IDF)...")
        self.vectorizer = TfidfVectorizer(
            max_features=2000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.8,
            sublinear_tf=True
        )
        X_train_vectorized = self.vectorizer.fit_transform(X_train_processed)
        
        print(f"🔄 Training {self.model_type} model...")
        self.model.fit(X_train_vectorized, y_train)
        print("✓ Model training complete!")
    
    def predict(self, X):
        """Predict on new samples"""
        X_processed = self.preprocess_texts(X)
        X_vectorized = self.vectorizer.transform(X_processed)
        return self.model.predict(X_vectorized)
    
    def predict_proba(self, X):
        """Get prediction probabilities"""
        X_processed = self.preprocess_texts(X)
        X_vectorized = self.vectorizer.transform(X_processed)
        return self.model.predict_proba(X_vectorized)
    
    def evaluate(self, X_test, y_test):
        """Evaluate model performance"""
        y_pred = self.predict(X_test)
        y_proba = self.predict_proba(X_test)
        
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_proba[:, 1])
        
        print("\n" + "="*50)
        print("MODEL EVALUATION RESULTS")
        print("="*50)
        print(f"Accuracy: {accuracy:.4f}")
        print(f"ROC-AUC Score: {roc_auc:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Real', 'Fake']))
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, y_pred))
        print("="*50)
        
        return {
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'classification_report': classification_report(y_test, y_pred, output_dict=True)
        }
    
    def save(self, model_path, vectorizer_path):
        """Save model and vectorizer"""
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        with open(vectorizer_path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
        print(f"✓ Model saved to {model_path}")
        print(f"✓ Vectorizer saved to {vectorizer_path}")
    
    @staticmethod
    def load(model_path, vectorizer_path):
        """Load trained model"""
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        with open(vectorizer_path, 'rb') as f:
            vectorizer = pickle.load(f)
        
        instance = FakeOfferDetectionModel()
        instance.model = model
        instance.vectorizer = vectorizer
        return instance


def train_model(csv_path='dataset/fake_offers_dataset.csv',
                model_output_path='app/model/fake_offer_model.pkl',
                vectorizer_output_path='app/model/vectorizer.pkl'):
    """
    Train the fake offer detection model
    """
    
    # Load dataset
    print(f"📂 Loading dataset from {csv_path}...")
    df = pd.read_csv(csv_path)
    print(f"✓ Loaded {len(df)} samples")
    print(f"  - Real offers: {(df['is_fake'] == 0).sum()}")
    print(f"  - Fake offers: {(df['is_fake'] == 1).sum()}")
    
    # Prepare data
    X = df['text'].values
    y = df['is_fake'].values
    
    # Split data
    print("\n🔀 Splitting data (80-20 train-test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"✓ Training set: {len(X_train)} samples")
    print(f"✓ Test set: {len(X_test)} samples")
    
    # Train model
    print("\n🤖 Training model...")
    model = FakeOfferDetectionModel(model_type='random_forest')
    model.fit(X_train, y_train)
    
    # Evaluate
    print("\n📊 Evaluating model...")
    model.evaluate(X_test, y_test)
    
    # Save model
    print("\n💾 Saving model...")
    os.makedirs(os.path.dirname(model_output_path), exist_ok=True)
    model.save(model_output_path, vectorizer_output_path)
    
    print("\n✅ Model training complete!")


if __name__ == '__main__':
    train_model()
