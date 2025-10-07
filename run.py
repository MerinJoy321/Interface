#!/usr/bin/env python3
"""
Main entry point for the Underwater Rover Interface
Handles startup, configuration, and error handling
"""

import os
import sys
import logging
import signal
import time
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def setup_logging():
    """Setup logging configuration"""
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/rover_interface.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Underwater Rover Interface...")
    return logger

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_modules = [
        'flask',
        'flask_socketio',
        'cv2',
        'mavsdk'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        print(f"❌ Missing required modules: {', '.join(missing_modules)}")
        print("Please run: pip install -r requirements.txt")
        return False
    
    return True

def check_cameras():
    """Check camera availability"""
    try:
        import cv2
        
        cameras_available = []
        for i in range(3):  # Check first 3 camera indices
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cameras_available.append(i)
                cap.release()
        
        if cameras_available:
            print(f"✓ Found cameras at indices: {cameras_available}")
            return True
        else:
            print("⚠ No cameras detected. Video streaming will not work.")
            return False
            
    except ImportError:
        print("⚠ OpenCV not available. Video streaming will not work.")
        return False

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print("\n🛑 Shutdown signal received. Stopping rover interface...")
    sys.exit(0)

def main():
    """Main function"""
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Setup logging
    logger = setup_logging()
    
    print("🤖 Underwater Rover Interface")
    print("=" * 40)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    # Check cameras
    print("📹 Checking cameras...")
    check_cameras()
    
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✓ Environment variables loaded")
    except ImportError:
        print("⚠ python-dotenv not installed. Using default configuration.")
    
    # Import and start the application
    try:
        from app.main import create_app
        
        print("🚀 Starting Flask application...")
        app, socketio = create_app()
        
        # Get configuration
        host = os.environ.get('HOST', '0.0.0.0')
        port = int(os.environ.get('PORT', 5000))
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        
        print(f"🌐 Server starting on {host}:{port}")
        print(f"📱 Web interface: http://{host}:{port}")
        print(f"📱 Mobile interface: http://[raspberry-pi-ip]:{port}")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 40)
        
        # Start the server
        socketio.run(
            app,
            host=host,
            port=port,
            debug=debug,
            use_reloader=False,
            log_output=True
        )
        
    except ImportError as e:
        logger.error(f"Failed to import application: {e}")
        print("❌ Failed to start application. Check your installation.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
