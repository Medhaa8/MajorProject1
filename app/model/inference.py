"""
Predictive Model Inference Module
Handles model loading and predictions
"""

import os
import pickle
import numpy as np
from typing import Dict, List, Tuple


class ModelInference:
    """
    Handles model loading and predictions for fake offer detection
    """
    
    _instance = None
    _model = None
    _vectorizer = None
    
    def __new__(cls):
        """Singleton pattern - ensure only one instance"""
        if cls._instance is None:
            cls._instance = super(ModelInference, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize model inference engine"""
        if self._model is None:
            self._load_model()
    
    @classmethod
    def _load_model(cls):
        """Load trained model and vectorizer from disk"""
        try:
            model_path = 'app/model/fake_offer_model.pkl'
            vectorizer_path = 'app/model/vectorizer.pkl'
            
            if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
                print("⚠️ Model files not found. Using dummy model for demo.")
                cls._model = None
                cls._vectorizer = None
                return
            
            with open(model_path, 'rb') as f:
                cls._model = pickle.load(f)
            
            with open(vectorizer_path, 'rb') as f:
                cls._vectorizer = pickle.load(f)
            
            print("✓ Model loaded successfully")
        
        except Exception as e:
            print(f"⚠️ Error loading model: {e}")
            cls._model = None
            cls._vectorizer = None
    
    def predict(self, text: str) -> Tuple[str, float]:
        """
        Predict if offer is fake or real
        Returns: (prediction, confidence_score)
        """
        if self._model is None or self._vectorizer is None:
            # Return dummy prediction if model not loaded
            return self._dummy_predict(text)
        
        try:
            # Preprocess and vectorize
            text_vectorized = self._vectorizer.transform([text])
            
            # Get prediction and probability
            prediction = self._model.predict(text_vectorized)[0]
            probability = self._model.predict_proba(text_vectorized)[0]
            
            # Confidence is the max probability
            confidence = max(probability) * 100
            
            # Prediction: 1 = Fake, 0 = Real
            pred_label = 'Fake' if prediction == 1 else 'Real'
            
            return pred_label, confidence
        
        except Exception as e:
            print(f"Error in prediction: {e}")
            return 'Unknown', 0.0
    
    def _dummy_predict(self, text: str) -> Tuple[str, float]:
        """
        Fallback prediction using pattern matching
        Used when model file is unavailable
        """
        # Count suspicious indicators
        suspicious_score = 0.0
        
        # Phishing indicators
        phishing_keywords = ['urgent', 'limited time', 'click here', 'verify', 
                            'confirm now', 'pay', 'password', 'otp']
        for keyword in phishing_keywords:
            if keyword in text.lower():
                suspicious_score += 15
        
        # Free email indicators
        if any(domain in text.lower() for domain in ['gmail.com', 'yahoo.com', 'outlook.com']):
            suspicious_score += 10
        
        # URL shorteners
        if any(short in text for short in ['bit.ly', 'tinyurl', 'short.link']):
            suspicious_score += 20
        
        # Structure indicators - real offers are formal
        if 'dear' in text.lower() or 'regards' in text.lower():
            suspicious_score -= 15
        
        # Cap the score
        suspicious_score = max(0, min(100, suspicious_score))
        
        if suspicious_score >= 60:
            prediction = 'Fake'
        elif suspicious_score >= 40:
            prediction = 'Suspicious'
        else:
            prediction = 'Real'
        
        return prediction, suspicious_score


# Global inference engine
inference_engine = ModelInference()


def get_prediction(text: str) -> Dict:
    """
    Get prediction for job offer text
    Returns comprehensive prediction details
    """
    prediction, confidence = inference_engine.predict(text)
    
    return {
        'prediction': prediction,
        'confidence': round(confidence, 1),
        'model_status': 'loaded' if inference_engine._model else 'not_loaded'
    }
