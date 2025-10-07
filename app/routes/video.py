"""
Video Streaming Routes
Handles video feed endpoints and camera control
"""

from flask import Blueprint, Response, request, jsonify, current_app
import cv2
import logging
import threading
import time
from datetime import datetime

logger = logging.getLogger(__name__)
video_bp = Blueprint('video', __name__)

def generate_frames(camera_name):
    """Generate video frames for streaming"""
    video_streamer = current_app.video_streamer
    
    while True:
        try:
            # Get frame from video streamer
            frame = video_streamer.get_frame_encoded(camera_name)
            
            if frame is not None:
                # Yield frame in MJPEG format
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            else:
                # Send placeholder frame if no camera feed
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + 
                       b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9' + b'\r\n')
            
            time.sleep(0.033)  # ~30 FPS
            
        except Exception as e:
            logger.error(f"Error generating frames for {camera_name}: {e}")
            break

@video_bp.route('/stream/<camera_name>')
def video_feed(camera_name):
    """Video streaming endpoint"""
    try:
        if camera_name not in ['front_camera', 'bottom_camera']:
            return jsonify({'error': 'Invalid camera name'}), 400
        
        return Response(generate_frames(camera_name),
                       mimetype='multipart/x-mixed-replace; boundary=frame')
    
    except Exception as e:
        logger.error(f"Error in video feed: {e}")
        return jsonify({'error': 'Video streaming error'}), 500

@video_bp.route('/capture/<camera_name>')
def capture_image(camera_name):
    """Capture image from specified camera"""
    try:
        if camera_name not in ['front_camera', 'bottom_camera']:
            return jsonify({'error': 'Invalid camera name'}), 400
        
        video_streamer = current_app.video_streamer
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"captures/{camera_name}_{timestamp}.jpg"
        
        result = video_streamer.capture_image(camera_name, filename)
        
        if result:
            return jsonify({
                'success': True,
                'filename': result,
                'message': 'Image captured successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to capture image'
            }), 500
    
    except Exception as e:
        logger.error(f"Error capturing image: {e}")
        return jsonify({'error': 'Image capture error'}), 500

@video_bp.route('/status')
def video_status():
    """Get video streaming status"""
    try:
        video_streamer = current_app.video_streamer
        
        status = {
            'streaming': video_streamer.is_streaming(),
            'cameras': video_streamer.get_camera_status(),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify({
            'success': True,
            'data': status
        })
    
    except Exception as e:
        logger.error(f"Error getting video status: {e}")
        return jsonify({'error': 'Video status error'}), 500

@video_bp.route('/start', methods=['POST'])
def start_streaming():
    """Start video streaming"""
    try:
        video_streamer = current_app.video_streamer
        video_streamer.start_streaming()
        
        return jsonify({
            'success': True,
            'message': 'Video streaming started'
        })
    
    except Exception as e:
        logger.error(f"Error starting video streaming: {e}")
        return jsonify({'error': 'Failed to start video streaming'}), 500

@video_bp.route('/stop', methods=['POST'])
def stop_streaming():
    """Stop video streaming"""
    try:
        video_streamer = current_app.video_streamer
        video_streamer.stop_streaming()
        
        return jsonify({
            'success': True,
            'message': 'Video streaming stopped'
        })
    
    except Exception as e:
        logger.error(f"Error stopping video streaming: {e}")
        return jsonify({'error': 'Failed to stop video streaming'}), 500
