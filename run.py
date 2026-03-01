"""
OfferShield AI - Entry Point
Main application launcher
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import Flask app
from app.app import app

if __name__ == '__main__':
    # Get configuration
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    print(f"""
    ╔════════════════════════════════════════════════════════════════════╗
    ║                   OFFERSHIELD AI - JOB SCAM DETECTOR               ║
    ║                      Version 1.0.0 | Secure                        ║
    ╚════════════════════════════════════════════════════════════════════╝
    
    🚀 Starting application...
    📍 Server: http://{host}:{port}
    🔧 Environment: {'Development' if debug else 'Production'}
    🛡️  Cybersecurity Features: Enabled
    ✨ Dark Mode: Enabled
    
    Press CTRL+C to stop the server.
    """)
    
    # Run application
    try:
        app.run(
            host=host,
            port=port,
            debug=debug,
            use_reloader=debug,
            use_debugger=debug
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
