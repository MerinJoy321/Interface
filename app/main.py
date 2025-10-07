"""
Underwater Rover Custom Interface - Main Flask Application
Entry point for the web server running on Raspberry Pi
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
import logging
from datetime import datetime

# Import custom modules
from .mavlink_handler import MAVLinkHandler
from .video_stream import VideoStreamer
from .data_logger import DataLogger
from .routes.api import api_bp
from .routes.websocket import websocket_bp
from .routes.controls import controls_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/rover_interface.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///rover_data.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    CORS(app)
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')
    
    # Initialize custom modules
    mavlink_handler = MAVLinkHandler(socketio)
    video_streamer = VideoStreamer()
    data_logger = DataLogger()
    
    # Register blueprints
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(websocket_bp, url_prefix='/ws')
    app.register_blueprint(controls_bp, url_prefix='/control')
    
    # Store instances in app context
    app.mavlink_handler = mavlink_handler
    app.video_streamer = video_streamer
    app.data_logger = data_logger
    app.socketio = socketio
    
    @app.route('/')
    def index():
        """Serve main dashboard"""
        return render_template('index.html')
    
    @app.route('/status')
    def status():
        """System status endpoint"""
        return jsonify({
            'status': 'operational',
            'timestamp': datetime.utcnow().isoformat(),
            'mavlink_connected': mavlink_handler.is_connected(),
            'video_streaming': video_streamer.is_streaming(),
            'data_logging': data_logger.is_logging()
        })
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app, socketio

if __name__ == '__main__':
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    # Create Flask app
    app, socketio = create_app()
    
    # Start the application
    logger.info("Starting Underwater Rover Interface...")
    socketio.run(
        app, 
        host='0.0.0.0', 
        port=5000, 
        debug=False,
        use_reloader=False
    )
