"""
Video Streaming Module
Handles dual camera streaming using OpenCV
"""

import cv2
import threading
import logging
import time
from typing import Optional, Dict
import numpy as np

logger = logging.getLogger(__name__)

class VideoStreamer:
    """Handles video streaming from dual cameras"""
    
    def __init__(self):
        self.cameras = {}
        self.streaming = False
        self.threads = {}
        self.frame_buffers = {}
        
        # Camera configurations
        self.camera_configs = {
            'front_camera': {
                'index': 0,  # USB camera index
                'width': 640,
                'height': 480,
                'fps': 30
            },
            'bottom_camera': {
                'index': 1,  # USB camera index
                'width': 640,
                'height': 480,
                'fps': 30
            }
        }
    
    def initialize_cameras(self):
        """Initialize camera connections"""
        for camera_name, config in self.camera_configs.items():
            try:
                cap = cv2.VideoCapture(config['index'])
                if cap.isOpened():
                    # Set camera properties
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config['width'])
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config['height'])
                    cap.set(cv2.CAP_PROP_FPS, config['fps'])
                    
                    self.cameras[camera_name] = cap
                    self.frame_buffers[camera_name] = None
                    logger.info(f"Initialized {camera_name}")
                else:
                    logger.warning(f"Failed to open {camera_name}")
                    
            except Exception as e:
                logger.error(f"Error initializing {camera_name}: {e}")
    
    def start_streaming(self):
        """Start video streaming threads"""
        if self.streaming:
            return
        
        self.initialize_cameras()
        
        for camera_name in self.cameras:
            if self.cameras[camera_name] and self.cameras[camera_name].isOpened():
                thread = threading.Thread(
                    target=self._stream_camera,
                    args=(camera_name,),
                    daemon=True
                )
                thread.start()
                self.threads[camera_name] = thread
        
        self.streaming = True
        logger.info("Video streaming started")
    
    def _stream_camera(self, camera_name: str):
        """Stream individual camera feed"""
        cap = self.cameras[camera_name]
        config = self.camera_configs[camera_name]
        
        while self.streaming and cap.isOpened():
            ret, frame = cap.read()
            if ret:
                # Resize frame if needed
                frame = cv2.resize(frame, (config['width'], config['height']))
                
                # Add timestamp overlay
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                cv2.putText(frame, timestamp, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Add camera name overlay
                cv2.putText(frame, camera_name.replace('_', ' ').title(), 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Store frame in buffer
                self.frame_buffers[camera_name] = frame
                
            else:
                logger.warning(f"Failed to read frame from {camera_name}")
                time.sleep(0.1)
    
    def get_frame(self, camera_name: str) -> Optional[np.ndarray]:
        """Get latest frame from specified camera"""
        return self.frame_buffers.get(camera_name)
    
    def get_frame_encoded(self, camera_name: str) -> Optional[bytes]:
        """Get encoded frame for web streaming"""
        frame = self.get_frame(camera_name)
        if frame is not None:
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if ret:
                return buffer.tobytes()
        return None
    
    def get_combined_frame(self) -> Optional[np.ndarray]:
        """Get combined frame with both cameras side by side"""
        front_frame = self.get_frame('front_camera')
        bottom_frame = self.get_frame('bottom_camera')
        
        if front_frame is not None and bottom_frame is not None:
            # Resize frames to same height
            height = min(front_frame.shape[0], bottom_frame.shape[0])
            front_resized = cv2.resize(front_frame, (int(front_frame.shape[1] * height / front_frame.shape[0]), height))
            bottom_resized = cv2.resize(bottom_frame, (int(bottom_frame.shape[1] * height / bottom_frame.shape[0]), height))
            
            # Combine horizontally
            combined = np.hstack((front_resized, bottom_resized))
            return combined
        
        return front_frame if front_frame is not None else bottom_frame
    
    def stop_streaming(self):
        """Stop video streaming"""
        self.streaming = False
        
        # Wait for threads to finish
        for thread in self.threads.values():
            thread.join(timeout=1.0)
        
        # Release camera resources
        for cap in self.cameras.values():
            if cap:
                cap.release()
        
        self.cameras.clear()
        self.threads.clear()
        self.frame_buffers.clear()
        
        logger.info("Video streaming stopped")
    
    def is_streaming(self):
        """Check if streaming is active"""
        return self.streaming
    
    def get_camera_status(self) -> Dict[str, bool]:
        """Get status of all cameras"""
        status = {}
        for camera_name, cap in self.cameras.items():
            status[camera_name] = cap is not None and cap.isOpened()
        return status
    
    def capture_image(self, camera_name: str, filename: str = None) -> Optional[str]:
        """Capture and save image from specified camera"""
        frame = self.get_frame(camera_name)
        if frame is not None:
            if filename is None:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"captures/{camera_name}_{timestamp}.jpg"
            
            # Create captures directory if it doesn't exist
            import os
            os.makedirs("captures", exist_ok=True)
            
            # Save image
            success = cv2.imwrite(filename, frame)
            if success:
                logger.info(f"Image saved: {filename}")
                return filename
            else:
                logger.error(f"Failed to save image: {filename}")
        
        return None
