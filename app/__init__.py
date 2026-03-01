"""
OfferShield AI - Application Package
Initialize Flask application and components
"""

from flask import Flask
from flask_cors import CORS

def create_app(config_name='development'):
    """
    Application factory function
    Creates and configures Flask application
    """
    app = Flask(__name__)
    
    # Load configuration
    if config_name == 'production':
        from app.config import ProductionConfig
        app.config.from_object(ProductionConfig)
    elif config_name == 'testing':
        from app.config import TestingConfig
        app.config.from_object(TestingConfig)
    else:
        from app.config import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": app.config.get('CORS_ORIGINS', ["*"])}})
    
    # Initialize extensions
    
    # Register blueprints (if using blueprints in future)
    # from app.routes import main_routes, api_routes
    # app.register_blueprint(main_routes.bp)
    # app.register_blueprint(api_routes.bp, url_prefix='/api')
    
    return app


__version__ = '1.0.0'
__author__ = 'AI Security Team'
__license__ = 'MIT'
