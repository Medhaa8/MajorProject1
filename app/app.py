"""
OfferShield AI - Flask Application
Main application setup and configuration
"""

import os
import json
from datetime import datetime
from functools import wraps
from typing import List
from flask import Flask, render_template, request, jsonify, session, send_file
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
import io

from app.config import get_config
from app.model import get_prediction, safety_calculator
from app.utils import (
    detect_suspicious_patterns, 
    analyze_email_and_urls,
    extract_emails,
    extract_urls
)


# Initialize Flask app
app = Flask(__name__)
config = get_config()
app.config.from_object(config)

# Enable CORS
CORS(app, resources={
    r"/api/*": {"origins": app.config.get('CORS_ORIGINS', ["*"])}
})

# In-memory storage for scans (in production, use database)
scans_history = []
admin_authenticated = False


# ============================================================================
# SECURITY & MIDDLEWARE
# ============================================================================

def require_admin(f):
    """Decorator to require admin authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_authenticated'):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function


@app.before_request
def before_request():
    """Set security headers"""
    response = app.make_default_options_response()
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'


# ============================================================================
# MAIN PAGE ROUTES
# ============================================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html', app_version='1.0.0')


@app.route('/analyze')
def analyze():
    """Analyze offer page"""
    return render_template('analyze.html')


@app.route('/dashboard')
def dashboard():
    """Dashboard with scan history"""
    return render_template('dashboard.html', scans=scans_history[-10:])


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/report')
def report():
    """Report scam page"""
    return render_template('report.html')


@app.route('/admin')
def admin_login():
    """Admin login page"""
    if session.get('admin_authenticated'):
        return render_template('admin_dashboard.html')
    return render_template('admin_login.html')


# ============================================================================
# API ROUTES
# ============================================================================

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    Analyze job offer for fake/scam detection
    POST body: {
        'text': 'job offer text',
        'source': 'email|whatsapp|direct'
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'Missing required field: text',
                'code': 'INVALID_INPUT'
            }), 400
        
        text = data.get('text', '').strip()
        source = data.get('source', 'direct')
        
        if not text or len(text) < 20:
            return jsonify({
                'error': 'Text must be at least 20 characters',
                'code': 'TEXT_TOO_SHORT'
            }), 400
        
        if len(text) > 10000:
            return jsonify({
                'error': 'Text exceeds maximum length (10000 characters)',
                'code': 'TEXT_TOO_LONG'
            }), 400
        
        # Get ML prediction
        ml_result = get_prediction(text)
        ml_prediction = ml_result['prediction']
        ml_confidence = ml_result['confidence']
        
        # Calculate safety score
        safety_result = safety_calculator.calculate_safety_score(
            text, ml_prediction, ml_confidence
        )
        
        # Extract details
        emails = extract_emails(text)
        urls = extract_urls(text)
        phishing_patterns = detect_suspicious_patterns(text)
        email_url_analysis = analyze_email_and_urls(text)
        
        # Build response
        response = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'source': source,
            
            # Main predictions
            'prediction': ml_prediction,
            'confidence': ml_confidence,
            
            # Safety metrics
            'safety_score': safety_result['safety_score'],
            'risk_level': safety_result['risk_level'],
            'risk_factors': safety_result['risk_factors'],
            
            # Detailed analysis
            'analysis': {
                'emails_found': emails,
                'urls_found': urls,
                'suspicious_emails': email_url_analysis.get('suspicious_emails', []),
                'suspicious_urls': email_url_analysis.get('suspicious_urls', []),
                'phishing_keywords': phishing_patterns.get('phishing_keywords', [])[:5],
                'payment_request': phishing_patterns.get('payment_request', False),
                'credential_request': len(phishing_patterns.get('credential_request', [])) > 0,
                'urgency_detected': phishing_patterns.get('urgency_detected', False),
            },
            
            # Recommendations
            'recommendations': _get_recommendations(safety_result['risk_level']),
        }
        
        # Store in history
        scan_record = {
            'id': len(scans_history) + 1,
            'timestamp': response['timestamp'],
            'text_preview': text[:100] + '...' if len(text) > 100 else text,
            'prediction': ml_prediction,
            'safety_score': safety_result['safety_score'],
            'risk_level': safety_result['risk_level'],
        }
        scans_history.append(scan_record)
        
        return jsonify(response), 200
    
    except Exception as e:
        print(f"Error in analyze endpoint: {e}")
        return jsonify({
            'error': 'Internal server error',
            'code': 'SERVER_ERROR'
        }), 500


@app.route('/api/url-check', methods=['POST'])
def api_url_check():
    """
    Analyze specific URL
    POST body: {'url': 'https://example.com'}
    """
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        analysis = analyze_email_and_urls(url)
        
        return jsonify({
            'success': True,
            'url': url,
            'analysis': analysis['urls_analysis'][0] if analysis['urls_analysis'] else {
                'url': url,
                'is_suspicious': False,
                'risk_score': 0,
                'flags': []
            }
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/email-check', methods=['POST'])
def api_email_check():
    """
    Analyze specific email
    POST body: {'email': 'user@example.com'}
    """
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email or '@' not in email:
            return jsonify({'error': 'Valid email is required'}), 400
        
        analysis = analyze_email_and_urls(f"From: {email}")
        
        return jsonify({
            'success': True,
            'email': email,
            'analysis': analysis['emails_analysis'][0] if analysis['emails_analysis'] else {
                'email': email,
                'is_valid': False,
                'risk_score': 0,
                'flags': []
            }
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/report-scam', methods=['POST'])
def api_report_scam():
    """
    Report a scam/fake offer
    """
    try:
        data = request.get_json()
        
        required_fields = ['email_subject', 'email_body', 'reporter_email']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # In production, save to database and send to authorities
        report = {
            'id': len(scans_history) + 100,
            'timestamp': datetime.now().isoformat(),
            'subject': data.get('email_subject'),
            'body': data.get('email_body'),
            'reporter_email': data.get('reporter_email'),
            'company': data.get('company', 'Unknown'),
            'status': 'received'
        }
        
        print(f"📢 Scam reported: {report['subject']}")
        
        return jsonify({
            'success': True,
            'message': 'Thank you for reporting! Your report has been received.',
            'report_id': report['id'],
            'next_steps': 'We will investigate this scam and alert the community.'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/scan-history', methods=['GET'])
def api_scan_history():
    """Get recent scans"""
    limit = request.args.get('limit', 10, type=int)
    return jsonify({
        'success': True,
        'scans': scans_history[-limit:],
        'total': len(scans_history)
    }), 200


@app.route('/api/export-report', methods=['POST'])
def api_export_report():
    """Export scan report as PDF (simplified JSON for now)"""
    try:
        data = request.get_json()
        report_data = json.dumps(data, indent=2)
        
        return send_file(
            io.BytesIO(report_data.encode('utf-8')),
            mimetype='application/json',
            as_attachment=True,
            download_name=f"offershield_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ADMIN ROUTES
# ============================================================================

@app.route('/api/admin/login', methods=['POST'])
def admin_login_api():
    """Admin login"""
    try:
        data = request.get_json()
        password = data.get('password', '')
        
        # Simple password check (in production, use proper authentication)
        if password == app.config.get('ADMIN_PASSWORD', 'admin123'):
            session['admin_authenticated'] = True
            return jsonify({
                'success': True,
                'message': 'Login successful'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid password'
            }), 401
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    """Admin logout"""
    session.clear()
    return jsonify({'success': True}), 200


@app.route('/api/admin/stats', methods=['GET'])
@require_admin
def admin_stats():
    """Get admin statistics"""
    total_scans = len(scans_history)
    fake_detected = sum(1 for s in scans_history if s['prediction'] == 'Fake')
    suspicious_detected = sum(1 for s in scans_history if s['prediction'] == 'Suspicious')
    
    return jsonify({
        'success': True,
        'total_scans': total_scans,
        'fake_detected': fake_detected,
        'suspicious_detected': suspicious_detected,
        'real_detected': total_scans - fake_detected - suspicious_detected,
        'detection_rate': round((fake_detected + suspicious_detected) / max(total_scans, 1) * 100, 1),
        'avg_safety_score': round(sum(s['safety_score'] for s in scans_history) / max(total_scans, 1), 1)
    }), 200


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def _get_recommendations(risk_level: str) -> List[str]:
    """Get recommendations based on risk level"""
    recommendations = {
        'Safe': [
            '✓ This appears to be a legitimate job offer',
            '✓ You can proceed with confidence',
            '• Still verify company contact details directly',
            '• Check official company website for recruitment'
        ],
        'Suspicious': [
            '⚠️ This offer has some warning signs',
            '• Do not share sensitive personal information',
            '• Verify the company directly via official channels',
            '• Ask for official offer letter and contract',
            '• Be cautious about any payment requests'
        ],
        'Likely Scam': [
            '🚨 This appears to be a SCAM or FAKE OFFER',
            '❌ DO NOT engage with this offer',
            '❌ DO NOT share any personal or financial information',
            '❌ DO NOT make any payments',
            '• Report this to the authentic company',
            '• Report to local authorities if money was lost',
            '• Report to cybercrime portal'
        ]
    }
    return recommendations.get(risk_level, [])


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# CONTEXT PROCESSORS
# ============================================================================

@app.context_processor
def inject_app_info():
    """Inject app info into templates"""
    return {
        'app_name': 'OfferShield AI',
        'app_version': '1.0.0',
        'current_year': datetime.now().year,
    }


if __name__ == '__main__':
    app.run(
        host=app.config.get('HOST', '0.0.0.0'),
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', False)
    )
