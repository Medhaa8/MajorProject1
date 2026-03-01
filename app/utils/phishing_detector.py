"""
Phishing and Social Engineering Detection
Detects malicious patterns in job offer messages
"""

import re
from typing import List, Dict, Tuple

# Phishing Keywords - indicates potential scam
PHISHING_KEYWORDS = {
    'urgent': 3.0,
    'limited time': 3.5,
    'act now': 3.0,
    'confirm now': 3.5,
    'verify identity': 3.5,
    'verify account': 3.5,
    'click here': 2.5,
    'update payment': 4.0,
    'update billing': 4.0,
    'suspicious activity': 3.0,
    'unusual activity': 3.0,
    'confirm password': 4.5,
    'reset password': 4.0,
    'confirm otp': 4.5,
    'send otp': 4.5,
    'pay upfront': 4.5,
    'processing fee': 4.0,
    'registration fee': 4.0,
    'document fee': 4.0,
    'background check fee': 4.0,
    'winning': 3.5,
    'congratulations': 2.0,
    'selected': 1.5,
    'chosen': 1.5,
    'exclusive': 2.0,
    'limited positions': 2.0,
    'risk free': 2.5,
    'guarantee': 2.5,
    'no experience needed': 2.5,
    'work from home': 1.5,
    'easy money': 3.5,
    'minimal work': 3.0,
}

# Social Engineering Keywords
SOCIAL_ENGINEERING_KEYWORDS = {
    'trust us': 2.0,
    'believe me': 2.0,
    'contact us personally': 2.5,
    'private message': 2.5,
    'do not share': 2.5,
    'keep this confidential': 2.5,
    'secret': 2.0,
    'don\'t tell': 2.0,
    'ceo': 1.5,
    'executive': 1.5,
    'director': 1.5,
    'urgent request': 3.0,
}

# Urgency Detection
URGENCY_KEYWORDS = {
    'asap': 3.0,
    'quick': 2.0,
    'hurry': 3.0,
    'deadline': 2.0,
    'expires': 3.0,
    'limited': 2.5,
    'today': 2.0,
    'immediately': 3.0,
    'emergency': 3.5,
}

# Suspicious Payment Keywords
PAYMENT_KEYWORDS = {
    'payment': 3.0,
    'pay': 2.5,
    'bank transfer': 3.5,
    'western union': 4.0,
    'bitcoin': 4.0,
    'cryptocurrency': 3.5,
    'wire money': 4.0,
    'credit card': 3.0,
    'debit card': 3.0,
    'upi': 3.5,
    'paypal': 2.5,
    'google pay': 2.5,
    'phone pay': 2.5,
    'amount': 1.5,
    'cost': 2.0,
    'fee': 2.5,
}

# Suspicious Personal Info Requests
PERSONAL_INFO_KEYWORDS = {
    'social security': 4.5,
    'ssn': 4.5,
    'passport': 3.5,
    'credit card': 3.0,
    'bank account': 3.5,
    'pan': 3.5,
    'aadhar': 3.5,
    'date of birth': 2.5,
    'mothers maiden': 2.5,
    'personal details': 2.5,
    'home address': 2.0,
    'phone number': 1.5,
}


def detect_phishing_keywords(text: str) -> Tuple[List[str], float]:
    """
    Detect phishing keywords in the text
    Returns: (list of detected keywords, total risk score)
    """
    text_lower = text.lower()
    detected = []
    risk_score = 0.0
    
    for keyword, weight in PHISHING_KEYWORDS.items():
        if keyword in text_lower:
            detected.append(keyword)
            risk_score += weight
    
    for keyword, weight in SOCIAL_ENGINEERING_KEYWORDS.items():
        if keyword in text_lower:
            detected.append(f"social_eng: {keyword}")
            risk_score += weight
    
    return detected, risk_score


def detect_urgency(text: str) -> Tuple[bool, List[str], float]:
    """
    Detect urgency language patterns
    Returns: (has_urgency, keywords_found, risk_score)
    """
    text_lower = text.lower()
    detected = []
    risk_score = 0.0
    
    for keyword, weight in URGENCY_KEYWORDS.items():
        if keyword in text_lower:
            detected.append(keyword)
            risk_score += weight
    
    has_urgency = len(detected) > 0
    return has_urgency, detected, risk_score


def detect_payment_request(text: str) -> Tuple[bool, List[str], float]:
    """
    Detect if offer asks for payment/money upfront
    Returns: (has_payment_request, keywords, risk_score)
    """
    text_lower = text.lower()
    detected = []
    risk_score = 0.0
    
    # High risk keywords
    high_risk = ['pay', 'payment', 'upfront', 'fee', 'processing', 'registration']
    
    for keyword, weight in PAYMENT_KEYWORDS.items():
        if keyword in text_lower:
            detected.append(keyword)
            risk_score += weight
            if keyword in high_risk:
                risk_score += 2.0  # Add extra weight for critical keywords
    
    has_payment = len(detected) > 0
    return has_payment, detected, risk_score


def detect_personal_info_request(text: str) -> Tuple[List[str], float]:
    """
    Detect if offer asks for sensitive personal information
    Returns: (detected_requests, risk_score)
    """
    text_lower = text.lower()
    detected = []
    risk_score = 0.0
    
    for keyword, weight in PERSONAL_INFO_KEYWORDS.items():
        if keyword in text_lower:
            detected.append(keyword)
            risk_score += weight
    
    return detected, risk_score


def detect_credential_requests(text: str) -> Tuple[List[str], float]:
    """
    Detect requests for credentials (password, OTP, etc.)
    Returns: (detected_credentials, risk_score)
    """
    text_lower = text.lower()
    detected = []
    risk_score = 0.0
    
    credential_patterns = {
        'password': 4.5,
        'otp': 4.5,
        'pin': 4.0,
        'secret code': 4.5,
        'authentication code': 4.0,
        'verification code': 3.5,
        'login credentials': 4.5,
        'username': 2.0,
    }
    
    for keyword, weight in credential_patterns.items():
        if keyword in text_lower:
            detected.append(keyword)
            risk_score += weight
    
    return detected, risk_score


def detect_suspicious_patterns(text: str) -> Dict:
    """
    Comprehensive pattern detection
    Returns dictionary of all detected patterns
    """
    phishing, phishing_score = detect_phishing_keywords(text)
    urgency, urgency_keywords, urgency_score = detect_urgency(text)
    payment_req, payment_keywords, payment_score = detect_payment_request(text)
    personal_info, personal_info_score = detect_personal_info_request(text)
    credentials, credential_score = detect_credential_requests(text)
    
    return {
        'phishing_keywords': phishing,
        'phishing_score': phishing_score,
        'urgency_detected': urgency,
        'urgency_keywords': urgency_keywords,
        'urgency_score': urgency_score,
        'payment_request': payment_req,
        'payment_keywords': payment_keywords,
        'payment_score': payment_score,
        'personal_info_request': personal_info,
        'personal_info_score': personal_info_score,
        'credential_request': credentials,
        'credential_score': credential_score,
        'total_risk_score': phishing_score + urgency_score + payment_score + 
                           personal_info_score + credential_score
    }
