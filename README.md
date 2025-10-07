# 🤖 Underwater Rover Interface

A comprehensive web-based interface for controlling and monitoring underwater robotic water sampling operations. Built with Flask, WebSockets, and modern web technologies for real-time control and data visualization.

## ✨ Features

### 🎮 Real-time Control
- **Dual Syringe Control**: Independent control of two water sampling syringes
- **Robotic Arm Control**: Open/close operations for sample collection
- **Light Control**: Underwater lighting system management
- **Emergency Stop**: Immediate system shutdown capability

### 📹 Video Streaming
- **Dual Camera Feeds**: Front and bottom camera views
- **Real-time Streaming**: MJPEG video streaming with low latency
- **Image Capture**: Save images from both cameras
- **Mobile Optimized**: Touch-friendly video controls

### 📊 Telemetry & Monitoring
- **Real-time Data**: Position, depth, battery, and system status
- **Interactive Map**: Live rover position with Leaflet.js
- **Data Logging**: Comprehensive GPS and telemetry logging
- **Export Functionality**: CSV data export for analysis

### 📱 Mobile Interface
- **Responsive Design**: Optimized for tablets and smartphones
- **Touch Controls**: Gesture-based navigation and control
- **Offline Capable**: Works without internet connection
- **Progressive Web App**: Installable on mobile devices

### 🔌 Hardware Integration
- **MAVLink Support**: Direct communication with Pixhawk/ArduSub
- **Servo Control**: PWM-based actuator control
- **Camera Integration**: USB camera support with OpenCV
- **Database Storage**: SQLite for data persistence

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Raspberry Pi 4 (recommended) or Pi 3B+
- USB cameras (2x)
- Pixhawk flight controller with ArduSub
- MAVLink-compatible connection

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd underwater-rover-interface
   ```

2. **Run setup script**
   ```bash
   python setup.py
   ```

3. **Start the interface**
   ```bash
   python run.py
   ```

4. **Access the web interface**
   - Local: `http://localhost:5000`
   - Mobile: `http://[raspberry-pi-ip]:5000`

### Quick Test
```bash
python test_system.py
```

## 🏗️ Architecture

### Backend (Python Flask)
- **Web Server**: Flask with SocketIO for real-time communication
- **MAVLink Handler**: MAVSDK-Python for flight controller communication
- **Video Streaming**: OpenCV and GStreamer for camera feeds
- **Data Logger**: SQLite database for telemetry and sample logging
- **REST API**: RESTful endpoints for control and data access

### Frontend (HTML5/JavaScript)
- **Dashboard**: Modern, responsive web interface
- **Real-time Updates**: WebSocket-based live data streaming
- **Map Integration**: Leaflet.js for position visualization
- **Mobile Optimization**: Touch-friendly controls and responsive design

### Hardware Integration
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Browser   │    │  Raspberry Pi   │    │    Pixhawk      │
│                 │◄──►│                 │◄──►│   (ArduSub)     │
│  - Dashboard    │    │  - Flask App    │    │  - Servo Ctrl   │
│  - Controls     │    │  - MAVLink      │    │  - Telemetry    │
│  - Video Feeds  │    │  - Video Stream │    │  - GPS          │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   USB Cameras   │    │   Data Logger   │    │   Actuators     │
│                 │    │                 │    │                 │
│  - Front View   │    │  - SQLite DB    │    │  - Syringes     │
│  - Bottom View  │    │  - CSV Export   │    │  - Robotic Arm  │
│  - MJPEG Stream │    │  - GPS Logging  │    │  - Lights       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📡 API Reference

### Control Endpoints
```http
POST /control/syringe1/trigger    # Trigger syringe 1
POST /control/syringe2/trigger    # Trigger syringe 2
POST /control/arm/open            # Open robotic arm
POST /control/arm/close           # Close robotic arm
POST /control/lights/on           # Turn lights on
POST /control/lights/off          # Turn lights off
POST /control/emergency/stop      # Emergency stop
```

### Telemetry Endpoints
```http
GET /api/telemetry/current        # Current telemetry data
GET /api/telemetry/battery        # Battery status
GET /api/telemetry/position       # Position data
GET /api/status                   # System status
```

### Data Management
```http
GET /api/logs/samples             # Sample collection history
POST /api/logs/sample             # Log new sample
GET /api/logs/telemetry           # Telemetry history
GET /api/export/samples           # Export samples to CSV
```

### Video Streaming
```http
GET /video/stream/front_camera    # Front camera MJPEG stream
GET /video/stream/bottom_camera   # Bottom camera MJPEG stream
POST /video/capture/front_camera  # Capture front camera image
POST /video/capture/bottom_camera # Capture bottom camera image
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```bash
# MAVLink Configuration
MAVLINK_CONNECTION=udp://:14540

# Camera Configuration
FRONT_CAMERA_INDEX=0
BOTTOM_CAMERA_INDEX=1
VIDEO_WIDTH=640
VIDEO_HEIGHT=480
VIDEO_FPS=30

# Server Configuration
HOST=0.0.0.0
PORT=5000
SECRET_KEY=your-secret-key
```

### Camera Setup
Update camera indices in `app/video_stream.py`:
```python
self.camera_configs = {
    'front_camera': {'index': 0, 'width': 640, 'height': 480, 'fps': 30},
    'bottom_camera': {'index': 1, 'width': 640, 'height': 480, 'fps': 30}
}
```

### MAVLink Configuration
Configure servo channels in `app/mavlink_handler.py`:
```python
self.servo_channels = {
    'syringe1': 9,           # ArduSub servo channel 9
    'syringe2': 10,          # ArduSub servo channel 10
    'robotic_arm': 11,       # ArduSub servo channel 11
    'additional_actuator': 12 # ArduSub servo channel 12
}
```

## 📱 Mobile Usage

### Touch Controls
- **Tap**: Select buttons and controls
- **Long Press**: Emergency stop confirmation
- **Swipe Up**: Scroll to top
- **Swipe Down**: Scroll to bottom
- **Pinch**: Zoom map (if enabled)

### Mobile Features
- **Responsive Layout**: Adapts to screen size
- **Touch Feedback**: Visual feedback for touch interactions
- **Offline Mode**: Works without internet connection
- **Installable**: Add to home screen as PWA

## 🛠️ Development

### Project Structure
```
underwater-rover-interface/
├── app/
│   ├── main.py                 # Flask application entry point
│   ├── mavlink_handler.py      # MAVLink communication
│   ├── video_stream.py         # Video streaming
│   ├── data_logger.py          # Data logging
│   ├── routes/
│   │   ├── api.py             # REST API endpoints
│   │   ├── controls.py        # Control endpoints
│   │   ├── websocket.py       # WebSocket handlers
│   │   └── video.py           # Video endpoints
│   ├── templates/
│   │   └── index.html         # Main dashboard
│   └── static/
│       ├── css/
│       │   ├── dashboard.css  # Main styles
│       │   └── mobile.css     # Mobile styles
│       └── js/
│           ├── dashboard.js   # Main JavaScript
│           └── mobile.js      # Mobile optimization
├── requirements.txt           # Python dependencies
├── setup.py                  # Setup script
├── run.py                    # Main entry point
├── test_system.py           # System tests
└── DEPLOYMENT.md            # Deployment guide
```

### Adding New Features
1. **Backend**: Add routes in `app/routes/`
2. **Frontend**: Update `app/static/js/dashboard.js`
3. **Database**: Modify `app/data_logger.py`
4. **Hardware**: Update `app/mavlink_handler.py`

### Testing
```bash
# Run system tests
python test_system.py

# Test individual components
python -c "from app.mavlink_handler import MAVLinkHandler; print('MAVLink OK')"
python -c "from app.video_stream import VideoStreamer; print('Video OK')"
python -c "from app.data_logger import DataLogger; print('Database OK')"
```

## 🚨 Troubleshooting

### Common Issues

#### Camera Not Working
```bash
# Check camera devices
ls /dev/video*

# Test with OpenCV
python -c "import cv2; print([i for i in range(3) if cv2.VideoCapture(i).isOpened()])"
```

#### MAVLink Connection Failed
- Check USB connection to Pixhawk
- Verify ArduSub is running
- Test with QGroundControl first
- Check connection string in configuration

#### Mobile Interface Issues
- Check network connectivity
- Verify firewall settings
- Ensure HOST=0.0.0.0 in configuration
- Test with different browsers

### Log Files
- **Application**: `logs/rover_interface.log`
- **Database**: `rover_data.db`
- **Captures**: `captures/` directory
- **Exports**: `exports/` directory

## 📄 License

MIT License - See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review log files
3. Test individual components
4. Check hardware connections
5. Verify software versions

## 🎯 Roadmap

- [ ] Authentication and user management
- [ ] Mission planning interface
- [ ] Autonomous sampling patterns
- [ ] Advanced data analytics
- [ ] Multi-rover support
- [ ] Cloud data synchronization
- [ ] Advanced video processing
- [ ] Machine learning integration

---

**Built with ❤️ for underwater exploration and research**