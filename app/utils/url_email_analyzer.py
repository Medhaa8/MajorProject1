"""
Email and URL Analysis Module
Detects fake email domains, suspicious URLs, and phishing links
"""

import re
from typing import List, Dict, Tuple
from urllib.parse import urlparse
import socket

# Legitimate Corporate Email Domains (commonly faked)
LEGITIMATE_DOMAINS = {
    'google.com', 'amazon.com', 'microsoft.com', 'apple.com',
    'ibm.com', 'accenture.com', 'infosys.com', 'tcs.com',
    'wipro.com', 'cognizant.com', 'deloitte.com', 'pwc.com',
    'github.com', 'linkedin.com', 'facebook.com', 'meta.com',
}

# Known Fake Email Domain Patterns
SUSPICIOUS_DOMAIN_PATTERNS = [
    r'.*\.tk$',  # Free domain
    r'.*\.ml$',  # Free domain
    r'.*\.ga$',  # Free domain
    r'.*\.cf$',  # Free domain
    r'admin.*\.com',
    r'noreply.*',
    r'noadmin.*',
]

# URL Shortening Services (high risk)
URL_SHORTENERS = {
    'bit.ly', 'tinyurl.com', 'ow.ly', 'short.link',
    'is.gd', 'goo.gl', 'tiny.cc', 'tr.im', 'u.to'
}

# Suspicious TLDs
SUSPICIOUS_TLDS = {
    '.tk', '.ml', '.ga', '.cf',  # Free domains
    '.xyz', '.top', '.download',  # Often abused
}

# Popular companies that scammers impersonate
IMPERSONATED_COMPANIES = {
    'google', 'amazon', 'microsoft', 'apple', 'facebook',
    'linkedin', 'uber', 'airbnb', 'netflix', 'paypal',
    'apple', 'tesla', 'spotify', 'dropbox', 'slack'
}


def is_free_email_domain(email: str) -> bool:
    """
    Check if email uses free email provider (suspicious for corporate offers)
    """
    free_providers = {
        'gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com',
        'aol.com', 'protonmail.com', 'mail.com', 'yandex.com',
        'mailinator.com', '10minutemail.com', 'tempmail.com'
    }
    
    domain = email.split('@')[1].lower() if '@' in email else ''
    return domain in free_providers


def extract_emails(text: str) -> List[str]:
    """Extract all email addresses from text"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)


def analyze_email_domain(email: str) -> Dict:
    """
    Analyze email domain for suspicious patterns
    Returns: Dictionary with domain analysis
    """
    if '@' not in email:
        return {
            'is_valid': False,
            'domain': None,
            'is_free_email': False,
            'risk_score': 5.0,
            'flags': ['Invalid email format']
        }
    
    domain = email.split('@')[1].lower()
    flags = []
    risk_score = 0.0
    
    # Check if free email provider
    if is_free_email_domain(email):
        flags.append('Uses free email provider (Gmail, Yahoo, etc.)')
        risk_score += 2.0
    
    # Check for legitimate domain impersonation
    for company in IMPERSONATED_COMPANIES:
        if company in domain and domain != f'{company}.com':
            flags.append(f'Potential impersonation of {company}')
            risk_score += 2.5
    
    # Check for suspicious patterns
    for pattern in SUSPICIOUS_DOMAIN_PATTERNS:
        if re.match(pattern, domain):
            flags.append('Matches suspicious domain pattern')
            risk_score += 2.5
    
    # Check for free TLDs
    for tld in SUSPICIOUS_TLDS:
        if domain.endswith(tld):
            flags.append(f'Uses suspicious TLD {tld}')
            risk_score += 2.5
    
    # Check for dots in weird places
    if '..' in domain:
        flags.append('Domain contains suspicious characters')
        risk_score += 2.0
    
    # Check length (very long domains are often fake)
    if len(domain) > 30:
        flags.append('Unusually long domain name')
        risk_score += 1.5
    
    return {
        'is_valid': True,
        'domain': domain,
        'is_free_email': is_free_email_domain(email),
        'risk_score': risk_score,
        'flags': flags if flags else ['No suspicious domain patterns detected']
    }


def extract_urls(text: str) -> List[str]:
    """
    Extract URLs from text
    """
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text)


def analyze_url(url: str) -> Dict:
    """
    Analyze URL for phishing and suspicious patterns
    Returns: Dictionary with URL analysis
    """
    flags = []
    risk_score = 0.0
    
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Check for URL shortener
        for shortener in URL_SHORTENERS:
            if shortener in domain:
                flags.append(f'Uses URL shortener ({shortener})')
                risk_score += 3.0
        
        # Check for suspicious TLDs
        for tld in SUSPICIOUS_TLDS:
            if domain.endswith(tld):
                flags.append(f'Uses suspicious TLD {tld}')
                risk_score += 2.5
        
        # Check for IP address instead of domain
        if re.match(r'^\d+\.\d+\.\d+\.\d+', domain):
            flags.append('URL uses IP address instead of domain')
            risk_score += 3.0
        
        # Check for @ symbol (phishing technique)
        if '@' in url:
            flags.append('URL contains @ symbol (phishing technique)')
            risk_score += 3.5
        
        # Check for very long URL
        if len(url) > 100:
            flags.append('Unusually long URL')
            risk_score += 1.5
        
        # Check for legitimate company impersonation
        for company in IMPERSONATED_COMPANIES:
            if company in domain and domain != f'{company}.com':
                flags.append(f'Potential impersonation of {company}')
                risk_score += 2.5
        
        # Check for free email in URL
        if 'gmail' in domain or 'yahoo' in domain or 'outlook' in domain:
            flags.append('URL uses free email provider domain')
            risk_score += 2.0
        
        # Check for numbers mimicking letters
        if re.search(r'[0o][0o]+', domain):
            flags.append('URL uses numbers to mimic letters')
            risk_score += 2.5
        
        return {
            'url': url,
            'domain': domain,
            'is_suspicious': risk_score > 3.0,
            'risk_score': risk_score,
            'flags': flags if flags else ['URL appears legitimate']
        }
    
    except Exception as e:
        return {
            'url': url,
            'domain': 'Unknown',
            'is_suspicious': True,
            'risk_score': 3.0,
            'flags': [f'Error parsing URL: {str(e)}']
        }


def analyze_email_and_urls(text: str) -> Dict:
    """
    Comprehensive email and URL analysis
    """
    emails = extract_emails(text)
    urls = extract_urls(text)
    
    email_analyses = [analyze_email_domain(email) for email in emails]
    url_analyses = [analyze_url(url) for url in urls]
    
    total_email_risk = sum(e['risk_score'] for e in email_analyses) if email_analyses else 0
    total_url_risk = sum(u['risk_score'] for u in url_analyses) if url_analyses else 0
    
    return {
        'emails_found': emails,
        'emails_analysis': email_analyses,
        'email_risk_score': total_email_risk,
        'urls_found': urls,
        'urls_analysis': url_analyses,
        'url_risk_score': total_url_risk,
        'total_risk_score': total_email_risk + total_url_risk,
        'suspicious_emails': [e for e in email_analyses if e['risk_score'] > 2.0],
        'suspicious_urls': [u for u in url_analyses if u['risk_score'] > 3.0]
    }
