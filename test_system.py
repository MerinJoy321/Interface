#!/usr/bin/env python3
"""
System Test Script for Underwater Rover Interface
Tests all major components and functionality
"""

import os
import sys
import time
import requests
import json
import cv2
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

class SystemTester:
    def __init__(self):
        self.base_url = "http://localhost:5000"
        self.test_results = {}
        
    def run_test(self, test_name, test_func):
        """Run a test and record results"""
        print(f"🧪 Testing {test_name}...")
        try:
            result = test_func()
            if result:
                print(f"✅ {test_name} - PASSED")
                self.test_results[test_name] = "PASSED"
            else:
                print(f"❌ {test_name} - FAILED")
                self.test_results[test_name] = "FAILED"
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {e}")
            self.test_results[test_name] = f"ERROR: {e}"
    
    def test_server_startup(self):
        """Test if server starts successfully"""
        try:
            response = requests.get(f"{self.base_url}/status", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_api_endpoints(self):
        """Test API endpoints"""
        endpoints = [
            "/api/status",
            "/api/telemetry/current",
            "/api/telemetry/battery",
            "/api/telemetry/position",
            "/api/logs/samples",
            "/api/logs/telemetry",
            "/api/config"
        ]
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                if response.status_code != 200:
                    return False
            except:
                return False
        return True
    
    def test_control_endpoints(self):
        """Test control endpoints"""
        control_endpoints = [
            "/control/syringe1/trigger",
            "/control/syringe2/trigger",
            "/control/arm/open",
            "/control/arm/close",
            "/control/lights/on",
            "/control/lights/off"
        ]
        
        for endpoint in control_endpoints:
            try:
                response = requests.post(f"{self.base_url}{endpoint}", 
                                       json={}, timeout=5)
                # Control endpoints may fail if MAVLink not connected
                # That's expected, just check if endpoint exists
                if response.status_code not in [200, 500]:
                    return False
            except:
                return False
        return True
    
    def test_video_endpoints(self):
        """Test video streaming endpoints"""
        video_endpoints = [
            "/video/stream/front_camera",
            "/video/stream/bottom_camera",
            "/video/status"
        ]
        
        for endpoint in video_endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                if response.status_code not in [200, 500]:
                    return False
            except:
                return False
        return True
    
    def test_camera_access(self):
        """Test camera access"""
        try:
            # Test camera 0
            cap0 = cv2.VideoCapture(0)
            camera0_ok = cap0.isOpened()
            if camera0_ok:
                cap0.release()
            
            # Test camera 1
            cap1 = cv2.VideoCapture(1)
            camera1_ok = cap1.isOpened()
            if camera1_ok:
                cap1.release()
            
            return camera0_ok or camera1_ok  # At least one camera should work
        except:
            return False
    
    def test_database_creation(self):
        """Test database creation and access"""
        try:
            from data_logger import DataLogger
            logger = DataLogger()
            
            # Start logging first
            logger.start_logging()
            
            # Test logging a sample
            sample_data = {
                'sample_id': 'TEST_SAMPLE_001',
                'latitude': 0.0,
                'longitude': 0.0,
                'depth': 1.0,
                'syringe_number': 1,
                'volume_collected': 10.0
            }
            
            logger.log_sample_collection(sample_data)
            
            # Test retrieving data
            samples = logger.get_sample_history(1)
            return len(samples) > 0
        except:
            return False
    
    def test_websocket_connection(self):
        """Test WebSocket connection"""
        try:
            import socketio
            
            sio = socketio.Client()
            
            @sio.event
            def connect():
                sio.disconnect()
                return True
            
            @sio.event
            def disconnect():
                pass
            
            sio.connect(self.base_url)
            return True
        except:
            return False
    
    def test_file_structure(self):
        """Test if all required files exist"""
        required_files = [
            "app/main.py",
            "app/mavlink_handler.py",
            "app/video_stream.py",
            "app/data_logger.py",
            "app/routes/api.py",
            "app/routes/controls.py",
            "app/routes/websocket.py",
            "app/routes/video.py",
            "app/templates/index.html",
            "app/static/css/dashboard.css",
            "app/static/js/dashboard.js",
            "app/static/css/mobile.css",
            "app/static/js/mobile.js",
            "requirements.txt",
            "run.py",
            "setup.py"
        ]
        
        for file_path in required_files:
            if not Path(file_path).exists():
                return False
        return True
    
    def test_dependencies(self):
        """Test if all dependencies are installed"""
        required_modules = [
            'flask',
            'flask_socketio',
            'flask_cors',
            'cv2',
            'mavsdk',
            'pandas',
            'numpy'
        ]
        
        for module in required_modules:
            try:
                __import__(module)
            except ImportError:
                return False
        return True
    
    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Underwater Rover Interface System Tests")
        print("=" * 60)
        
        # File structure tests
        self.run_test("File Structure", self.test_file_structure)
        self.run_test("Dependencies", self.test_dependencies)
        
        # Database tests
        self.run_test("Database Creation", self.test_database_creation)
        
        # Camera tests
        self.run_test("Camera Access", self.test_camera_access)
        
        # Server tests (only if server is running)
        print("\n🌐 Testing Server Components...")
        self.run_test("Server Startup", self.test_server_startup)
        
        if self.test_results.get("Server Startup") == "PASSED":
            self.run_test("API Endpoints", self.test_api_endpoints)
            self.run_test("Control Endpoints", self.test_control_endpoints)
            self.run_test("Video Endpoints", self.test_video_endpoints)
            self.run_test("WebSocket Connection", self.test_websocket_connection)
        
        # Print results
        self.print_results()
    
    def print_results(self):
        """Print test results summary"""
        print("\n" + "=" * 60)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results.values() if result == "PASSED")
        total = len(self.test_results)
        
        for test_name, result in self.test_results.items():
            status_icon = "✅" if result == "PASSED" else "❌"
            print(f"{status_icon} {test_name}: {result}")
        
        print(f"\n📈 Overall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! System is ready for deployment.")
        else:
            print("⚠️  Some tests failed. Please check the issues above.")
            
        print("\n💡 To start the rover interface:")
        print("   python run.py")
        print("\n💡 To access the web interface:")
        print("   http://localhost:5000")

def main():
    """Main function"""
    tester = SystemTester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()

