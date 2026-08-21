#!/usr/bin/env python3
"""
Startup script for Adaptive Traffic Control System
"""
import os
import sys
from app import app

def main():
    """Main startup function"""
    print("🚦 Starting Adaptive Traffic Control System...")
    print("=" * 50)
    
    # Check for required environment variables
    if not os.environ.get('SECRET_KEY'):
        print("⚠️  Warning: SECRET_KEY not set. Using default (not recommended for production)")
    
    if not os.environ.get('TOMTOM_API_KEY'):
        print("⚠️  Warning: TOMTOM_API_KEY not set. Some features may not work")
    
    # Display startup information
    print("🌐 Server starting on: http://localhost:5000")
    print("🔑 Default login credentials:")
    print("   Username: admin | Password: admin123")
    print("   Username: user1 | Password: password1")
    print("=" * 50)
    print("🚀 Features available:")
    print("   ✅ Real-time traffic monitoring")
    print("   ✅ AI-powered predictions")
    print("   ✅ Emergency vehicle detection")
    print("   ✅ Interactive traffic map")
    print("   ✅ Dark/Light theme toggle")
    print("   ✅ Mobile responsive design")
    print("=" * 50)
    
    # Start the Flask application
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()





