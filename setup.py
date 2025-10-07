"""
Setup script for Underwater Rover Interface
Installs dependencies and initializes the system
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e.stderr}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        'captures',
        'exports',
        'static/css',
        'static/js',
        'templates',
        'app/routes'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        print("Failed to install Python dependencies")
        return False
    return True

def setup_environment():
    """Setup environment configuration"""
    if not os.path.exists('.env'):
        if os.path.exists('config.env.example'):
            shutil.copy('config.env.example', '.env')
            print("✓ Created .env file from example")
        else:
            print("⚠ No .env file found. Please create one manually.")
    else:
        print("✓ .env file already exists")

def check_camera_access():
    """Check if cameras are accessible"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera 0 is accessible")
            cap.release()
        else:
            print("⚠ Camera 0 is not accessible")
        
        cap = cv2.VideoCapture(1)
        if cap.isOpened():
            print("✓ Camera 1 is accessible")
            cap.release()
        else:
            print("⚠ Camera 1 is not accessible")
    except ImportError:
        print("⚠ OpenCV not installed, cannot check camera access")
    except Exception as e:
        print(f"⚠ Error checking camera access: {e}")

def setup_database():
    """Initialize database"""
    try:
        from app.data_logger import DataLogger
        logger = DataLogger()
        print("✓ Database initialized")
    except Exception as e:
        print(f"⚠ Database initialization failed: {e}")

def main():
    """Main setup function"""
    print("🚀 Setting up Underwater Rover Interface...")
    print("=" * 50)
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not install_dependencies():
        print("❌ Setup failed: Could not install dependencies")
        sys.exit(1)
    
    # Setup environment
    print("\n⚙️ Setting up environment...")
    setup_environment()
    
    # Check camera access
    print("\n📹 Checking camera access...")
    check_camera_access()
    
    # Setup database
    print("\n🗄️ Setting up database...")
    setup_database()
    
    print("\n" + "=" * 50)
    print("✅ Setup completed successfully!")
    print("\nTo start the rover interface:")
    print("  python app/main.py")
    print("\nTo access the web interface:")
    print("  http://localhost:5000")
    print("\nFor mobile access:")
    print("  http://[raspberry-pi-ip]:5000")

if __name__ == "__main__":
    main()
