# Underwater Rover Interface - Deployment Guide

## Quick Start

### 1. Setup (Raspberry Pi)

```bash
# Clone or download the project
cd /path/to/rover-interface

# Run setup script
python setup.py

# Start the interface
python run.py
```

### 2. Access the Interface

- **Web Interface**: `http://localhost:5000`
- **Mobile Interface**: `http://[raspberry-pi-ip]:5000`
- **API Documentation**: `http://localhost:5000/api/status`

## Hardware Requirements

### Raspberry Pi Setup
- **Model**: Raspberry Pi 4 (recommended) or Pi 3B+
- **OS**: Raspberry Pi OS (64-bit recommended)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 32GB SD card minimum

### Camera Setup
- **Front Camera**: USB camera (index 0)
- **Bottom Camera**: USB camera (index 1)
- **Resolution**: 640x480 (configurable)
- **FPS**: 30 (configurable)

### MAVLink Connection
- **Flight Controller**: Pixhawk with ArduSub
- **Connection**: USB or UART
- **Protocol**: MAVLink 2.0

## Software Dependencies

### Python Packages
```bash
pip install -r requirements.txt
```

### System Packages (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3-pip python3-venv
sudo apt install libopencv-dev python3-opencv
sudo apt install gstreamer1.0-tools gstreamer1.0-plugins-base
sudo apt install gstreamer1.0-plugins-good gstreamer1.0-plugins-bad
```

## Configuration

### Environment Variables
Copy `config.env.example` to `.env` and configure:

```bash
# MAVLink Configuration
MAVLINK_CONNECTION=udp://:14540

# Camera Configuration
FRONT_CAMERA_INDEX=0
BOTTOM_CAMERA_INDEX=1

# Server Configuration
HOST=0.0.0.0
PORT=5000
```

### Camera Configuration
Update camera indices in `app/video_stream.py`:
```python
self.camera_configs = {
    'front_camera': {
        'index': 0,  # Change to your camera index
        'width': 640,
        'height': 480,
        'fps': 30
    },
    'bottom_camera': {
        'index': 1,  # Change to your camera index
        'width': 640,
        'height': 480,
        'fps': 30
    }
}
```

## API Endpoints

### Control Endpoints
```
POST /control/syringe1/trigger    # Trigger syringe 1
POST /control/syringe2/trigger    # Trigger syringe 2
POST /control/arm/open            # Open robotic arm
POST /control/arm/close           # Close robotic arm
POST /control/lights/on           # Turn lights on
POST /control/lights/off          # Turn lights off
POST /control/emergency/stop      # Emergency stop
```

### Telemetry Endpoints
```
GET /api/telemetry/current        # Current telemetry
GET /api/telemetry/battery        # Battery status
GET /api/telemetry/position       # Position data
```

### Data Logging
```
GET /api/logs/samples             # Sample history
POST /api/logs/sample             # Log sample
GET /api/logs/telemetry           # Telemetry history
```

### Video Streaming
```
GET /video/stream/front_camera    # Front camera feed
GET /video/stream/bottom_camera   # Bottom camera feed
POST /video/capture/front_camera  # Capture front image
POST /video/capture/bottom_camera # Capture bottom image
```

## WebSocket Events

### Client to Server
```javascript
socket.emit('request_telemetry');     // Request telemetry
socket.emit('start_video');           // Start video streaming
socket.emit('stop_video');            // Stop video streaming
socket.emit('start_logging');         // Start data logging
socket.emit('stop_logging');          // Stop data logging
```

### Server to Client
```javascript
socket.on('telemetry_update', (data) => { ... });    // Telemetry data
socket.on('position_update', (data) => { ... });     // Position update
socket.on('battery_update', (data) => { ... });      // Battery update
socket.on('system_alert', (data) => { ... });        // System alerts
```

## Troubleshooting

### Common Issues

#### 1. Camera Not Detected
```bash
# Check available cameras
ls /dev/video*

# Test camera with OpenCV
python -c "import cv2; print([i for i in range(3) if cv2.VideoCapture(i).isOpened()])"
```

#### 2. MAVLink Connection Failed
- Check USB connection to Pixhawk
- Verify ArduSub is running
- Test with QGroundControl first
- Check connection string in configuration

#### 3. Video Streaming Issues
- Ensure cameras are not used by other applications
- Check camera permissions
- Verify OpenCV installation
- Test with lower resolution/fps

#### 4. Mobile Interface Not Working
- Check network connectivity
- Verify firewall settings
- Ensure HOST=0.0.0.0 in configuration
- Test with different mobile browsers

### Log Files
- **Application Logs**: `logs/rover_interface.log`
- **Error Logs**: Check console output
- **Database**: `rover_data.db`

### Performance Optimization

#### For Raspberry Pi 3B+
```python
# Reduce video quality
VIDEO_WIDTH=320
VIDEO_HEIGHT=240
VIDEO_FPS=15

# Reduce telemetry frequency
TELEMETRY_INTERVAL=2.0
```

#### For Raspberry Pi 4
```python
# Full quality settings
VIDEO_WIDTH=640
VIDEO_HEIGHT=480
VIDEO_FPS=30
```

## Security Considerations

### Network Security
- Use HTTPS in production
- Implement authentication
- Restrict network access
- Use VPN for remote access

### Data Security
- Encrypt sensitive data
- Regular database backups
- Secure file permissions
- Monitor access logs

## Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app.main:app
```

### Using systemd Service
Create `/etc/systemd/system/rover-interface.service`:
```ini
[Unit]
Description=Underwater Rover Interface
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/path/to/rover-interface
ExecStart=/usr/bin/python3 run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable rover-interface
sudo systemctl start rover-interface
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name rover.local;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /socket.io/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review log files
3. Test individual components
4. Check hardware connections
5. Verify software versions

## License

MIT License - See LICENSE file for details.

