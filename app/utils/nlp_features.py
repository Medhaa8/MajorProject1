"""
NLP Feature Extraction and Preprocessing
Uses spaCy and NLTK for text analysis
"""

import re
import string
from typing import List, Dict
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

# Download required NLTK data (run once)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')


class TextPreprocessor:
    """Preprocesses text for ML model"""
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www.\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        return word_tokenize(text)
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """Remove common stopwords"""
        return [token for token in tokens if token not in self.stop_words and len(token) > 2]
    
    def preprocess(self, text: str) -> List[str]:
        """
        Complete preprocessing pipeline
        """
        cleaned = self.clean_text(text)
        tokens = self.tokenize(cleaned)
        tokens = self.remove_stopwords(tokens)
        return tokens


class FeatureExtractor:
    """Extracts features from text for ML model"""
    
    @staticmethod
    def get_text_statistics(text: str) -> Dict:
        """Extract statistical features"""
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        
        return {
            'word_count': len(words),
            'sentence_count': max(len(sentences) - 1, 0),
            'avg_word_length': sum(len(w) for w in words) / len(words) if words else 0,
            'avg_sentence_length': len(words) / max(len(sentences) - 1, 1) if sentences else 0,
            'unique_words': len(set(w.lower() for w in words)),
            'text_length': len(text),
            'digit_count': sum(1 for c in text if c.isdigit()),
            'uppercase_count': sum(1 for c in text if c.isupper()),
        }
    
    @staticmethod
    def get_linguistic_features(text: str) -> Dict:
        """Extract linguistic features"""
        lower_text = text.lower()
        
        return {
            'has_exclamation': '!' in text,
            'has_question': '?' in text,
            'exclamation_count': text.count('!'),
            'question_count': text.count('?'),
            'all_caps_words': len([w for w in text.split() if w.isupper() and len(w) > 1]),
            'has_urls': bool(re.search(r'http\S+|www.\S+', lower_text)),
            'has_emails': bool(re.search(r'\S+@\S+', lower_text)),
            'has_numbers': any(c.isdigit() for c in text),
            'has_special_chars': any(c in text for c in '!@#$%^&*()'),
        }
    
    @staticmethod
    def get_sentiment_indicators(text: str) -> Dict:
        """Simple sentiment analysis indicators"""
        lower_text = text.lower()
        
        positive_words = {
            'excellent', 'amazing', 'wonderful', 'great', 'fantastic',
            'perfect', 'incredible', 'best', 'awesome', 'love'
        }
        
        negative_words = {
            'bad', 'terrible', 'horrible', 'awful', 'poor',
            'worst', 'hate', 'terrible', 'scary', 'dangerous'
        }
        
        urgent_words = {
            'urgent', 'asap', 'immediately', 'quickly', 'hurry',
            'deadline', 'expires', 'limited', 'today'
        }
        
        positive_count = sum(1 for word in positive_words if word in lower_text)
        negative_count = sum(1 for word in negative_words if word in lower_text)
        urgent_count = sum(1 for word in urgent_words if word in lower_text)
        
        return {
            'positive_word_count': positive_count,
            'negative_word_count': negative_count,
            'urgent_word_count': urgent_count,
            'sentiment_ratio': (positive_count - negative_count) / (positive_count + negative_count + 1),
        }
    
    @staticmethod
    def extract_all_features(text: str) -> Dict:
        """Extract all features from text"""
        stats = FeatureExtractor.get_text_statistics(text)
        linguistic = FeatureExtractor.get_linguistic_features(text)
        sentiment = FeatureExtractor.get_sentiment_indicators(text)
        
        return {
            'statistics': stats,
            'linguistic': linguistic,
            'sentiment': sentiment
        }
