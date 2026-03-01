"""
Safety Score Calculation Engine
Combines ML prediction, security features, and risk analysis
"""

from typing import Dict, List
from app.utils.phishing_detector import detect_suspicious_patterns, detect_payment_request, detect_credential_requests
from app.utils.url_email_analyzer import analyze_email_and_urls


class SafetyScoreCalculator:
    """
    Calculates comprehensive safety score based on multiple factors
    Safety Score Range: 0-100 (Higher = Safer)
    """
    
    # Weight distribution
    ML_MODEL_WEIGHT = 0.35
    PHISHING_WEIGHT = 0.25
    EMAIL_URL_WEIGHT = 0.20
    PAYMENT_WEIGHT = 0.15
    CREDENTIAL_WEIGHT = 0.05
    
    def __init__(self):
        """Initialize safety score calculator"""
        pass
    
    def calculate_safety_score(self, text: str, ml_prediction: str, ml_confidence: float) -> Dict:
        """
        Calculate comprehensive safety score
        
        Args:
            text: Job offer text to analyze
            ml_prediction: ML model prediction ('Real', 'Fake', 'Suspicious')
            ml_confidence: ML model confidence (0-100)
        
        Returns:
            Dictionary with safety score and breakdown
        """
        
        # 1. ML Model Score (0-100, higher = safer)
        ml_score = self._calculate_ml_score(ml_prediction, ml_confidence)
        
        # 2. Phishing Detection Score
        phishing_analysis = detect_suspicious_patterns(text)
        phishing_score = self._calculate_phishing_score(phishing_analysis)
        
        # 3. Email and URL Analysis Score
        email_url_analysis = analyze_email_and_urls(text)
        email_url_score = self._calculate_email_url_score(email_url_analysis)
        
        # 4. Payment Request Score
        has_payment, payment_keywords, payment_risk = detect_payment_request(text)
        payment_score = self._calculate_payment_score(has_payment, payment_risk)
        
        # 5. Credential Request Score
        credentials, credential_risk = detect_credential_requests(text)
        credential_score = self._calculate_credential_score(len(credentials) > 0, credential_risk)
        
        # Calculate weighted final score
        final_score = (
            ml_score * self.ML_MODEL_WEIGHT +
            phishing_score * self.PHISHING_WEIGHT +
            email_url_score * self.EMAIL_URL_WEIGHT +
            payment_score * self.PAYMENT_WEIGHT +
            credential_score * self.CREDENTIAL_WEIGHT
        )
        
        # Round to nearest integer
        final_score = int(round(final_score))
        
        # Determine risk level
        risk_level = self._get_risk_level(final_score)
        
        # Extract risk factors
        risk_factors = self._extract_risk_factors(
            ml_prediction, phishing_analysis, email_url_analysis,
            has_payment, len(credentials) > 0
        )
        
        return {
            'safety_score': final_score,
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'analysis': {
                'ml_score': ml_score,
                'phishing_score': phishing_score,
                'email_url_score': email_url_score,
                'payment_score': payment_score,
                'credential_score': credential_score,
            },
            'detailed_analysis': {
                'ml_model': {'prediction': ml_prediction, 'confidence': ml_confidence},
                'phishing': phishing_analysis,
                'email_url': email_url_analysis,
                'payment': {'requested': has_payment, 'keywords': payment_keywords},
                'credentials': {'requested': len(credentials) > 0, 'types': credentials}
            }
        }
    
    def _calculate_ml_score(self, prediction: str, confidence: float) -> float:
        """
        Calculate score from ML model prediction
        Fake = 20, Suspicious = 50, Real = 85
        Adjusted by confidence
        """
        base_scores = {
            'Fake': 10,
            'Suspicious': 45,
            'Real': 80
        }
        
        base_score = base_scores.get(prediction, 50)
        
        # Adjust by confidence (only if fairly confident)
        if confidence > 80:
            return base_score
        elif confidence > 60:
            return base_score + 10
        else:
            return min(base_score + 20, 75)  # Cap at 75 for low confidence
    
    def _calculate_phishing_score(self, phishing_analysis: Dict) -> float:
        """
        Calculate score from phishing analysis
        Higher total_risk_score = lower safety_score
        """
        risk_score = phishing_analysis.get('total_risk_score', 0)
        
        # Convert risk to safety (inverse relationship)
        # 0 risk = 100 safe, more risk = less safe
        if risk_score == 0:
            return 100
        elif risk_score < 5:
            return 85
        elif risk_score < 10:
            return 70
        elif risk_score < 15:
            return 55
        elif risk_score < 25:
            return 40
        else:
            return max(0, 50 - risk_score / 2)
    
    def _calculate_email_url_score(self, email_url_analysis: Dict) -> float:
        """
        Calculate score from email and URL analysis
        Based on number and severity of suspicious elements
        """
        suspicious_emails = len(email_url_analysis.get('suspicious_emails', []))
        suspicious_urls = len(email_url_analysis.get('suspicious_urls', []))
        total_risk = email_url_analysis.get('total_risk_score', 0)
        
        risk_count = suspicious_emails + suspicious_urls
        
        if risk_count == 0 and total_risk == 0:
            return 100
        elif risk_count <= 1 and total_risk < 5:
            return 80
        elif risk_count <= 2 and total_risk < 10:
            return 60
        elif risk_count <= 3:
            return 40
        else:
            return max(0, 50 - total_risk / 2)
    
    def _calculate_payment_score(self, has_payment: bool, risk_score: float) -> float:
        """
        Calculate score based on payment requests
        Asking for payment is high risk
        """
        if not has_payment:
            return 100
        
        if risk_score < 3:
            return 80
        elif risk_score < 6:
            return 60
        elif risk_score < 10:
            return 40
        else:
            return max(0, 30 - risk_score)
    
    def _calculate_credential_score(self, has_credentials: bool, risk_score: float) -> float:
        """
        Calculate score based on credential requests
        Asking for credentials is high risk
        """
        if not has_credentials:
            return 100
        
        if risk_score < 4:
            return 65
        elif risk_score < 8:
            return 40
        else:
            return max(0, 20 - risk_score)
    
    def _get_risk_level(self, safety_score: int) -> str:
        """
        Determine risk level based on safety score
        """
        if safety_score >= 75:
            return 'Safe'
        elif safety_score >= 50:
            return 'Suspicious'
        else:
            return 'Likely Scam'
    
    def _extract_risk_factors(self, ml_prediction: str, phishing_analysis: Dict,
                              email_url_analysis: Dict, has_payment: bool,
                              has_credentials: bool) -> List[str]:
        """
        Extract key risk factors for display
        """
        risk_factors = []
        
        # ML Model factors
        if ml_prediction == 'Fake':
            risk_factors.append('ML Model: Likely Scam')
        elif ml_prediction == 'Suspicious':
            risk_factors.append('ML Model: Suspicious Pattern')
        
        # Phishing factors
        phishing_kw = phishing_analysis.get('phishing_keywords', [])[:3]  # Top 3
        if phishing_kw:
            risk_factors.extend([f'Phishing: {kw}' for kw in phishing_kw])
        
        # Email/URL factors
        suspicious_emails = email_url_analysis.get('suspicious_emails', [])
        if suspicious_emails:
            risk_factors.append(f"Suspicious Email Domain: {suspicious_emails[0]['domain']}")
        
        suspicious_urls = email_url_analysis.get('suspicious_urls', [])
        if suspicious_urls:
            risk_factors.append(f"Suspicious URL Detected")
        
        # Payment factor
        if has_payment:
            risk_factors.append('Asks for Payment/Money')
        
        # Credentials factor
        if has_credentials:
            risk_factors.append('Requests Credentials (Password/OTP)')
        
        # Urgency
        urgency_kw = phishing_analysis.get('urgency_keywords', [])
        if urgency_kw:
            risk_factors.append('Uses Urgency Language')
        
        return risk_factors[:8]  # Return top 8 factors


# Global calculator instance
safety_calculator = SafetyScoreCalculator()
