"""
WebSocket Routes
Handles real-time communication for telemetry and control updates
"""

from flask import Blueprint, request, current_app
from flask_socketio import emit, join_room, leave_room
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)
websocket_bp = Blueprint('websocket', __name__)

@websocket_bp.route('/connect')
def handle_connect():
    """Handle WebSocket connection"""
    logger.info(f"Client connected: {request.sid}")
    emit('connected', {'message': 'Connected to rover interface'})

@websocket_bp.route('/disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    logger.info(f"Client disconnected: {request.sid}")

@websocket_bp.route('/join_room')
def handle_join_room(data):
    """Join a specific room for targeted updates"""
    room = data.get('room', 'general')
    join_room(room)
    emit('joined_room', {'room': room})
    logger.info(f"Client {request.sid} joined room: {room}")

@websocket_bp.route('/leave_room')
def handle_leave_room(data):
    """Leave a specific room"""
    room = data.get('room', 'general')
    leave_room(room)
    emit('left_room', {'room': room})
    logger.info(f"Client {request.sid} left room: {room}")

@websocket_bp.route('/request_telemetry')
def handle_request_telemetry():
    """Request current telemetry data"""
    try:
        mavlink_handler = current_app.mavlink_handler
        telemetry = mavlink_handler.get_telemetry()
        
        emit('telemetry_data', {
            'data': telemetry,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error sending telemetry: {e}")
        emit('error', {'message': 'Failed to get telemetry data'})

@websocket_bp.route('/request_status')
def handle_request_status():
    """Request system status"""
    try:
        mavlink_handler = current_app.mavlink_handler
        video_streamer = current_app.video_streamer
        data_logger = current_app.data_logger
        
        status = {
            'mavlink_connected': mavlink_handler.is_connected(),
            'video_streaming': video_streamer.is_streaming(),
            'data_logging': data_logger.is_logging(),
            'camera_status': video_streamer.get_camera_status(),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        emit('status_update', status)
    except Exception as e:
        logger.error(f"Error sending status: {e}")
        emit('error', {'message': 'Failed to get system status'})

@websocket_bp.route('/control_command')
def handle_control_command(data):
    """Handle control commands via WebSocket"""
    try:
        command = data.get('command')
        parameters = data.get('parameters', {})
        
        if command == 'trigger_syringe':
            syringe_num = parameters.get('syringe_number', 1)
            duration = parameters.get('duration', 2.0)
            
            # Emit command to control room
            emit('control_command', {
                'command': 'trigger_syringe',
                'parameters': {
                    'syringe_number': syringe_num,
                    'duration': duration
                }
            }, room='control')
            
        elif command == 'control_arm':
            action = parameters.get('action', 'open')
            
            emit('control_command', {
                'command': 'control_arm',
                'parameters': {'action': action}
            }, room='control')
            
        elif command == 'control_lights':
            state = parameters.get('state', 'on')
            
            emit('control_command', {
                'command': 'control_lights',
                'parameters': {'state': state}
            }, room='control')
            
        else:
            emit('error', {'message': f'Unknown command: {command}'})
            return
        
        emit('command_sent', {
            'command': command,
            'parameters': parameters,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error handling control command: {e}")
        emit('error', {'message': 'Failed to process control command'})

@websocket_bp.route('/start_logging')
def handle_start_logging():
    """Start data logging"""
    try:
        data_logger = current_app.data_logger
        data_logger.start_logging()
        
        emit('logging_started', {
            'message': 'Data logging started',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Broadcast to all clients
        emit('system_update', {
            'type': 'logging_started',
            'message': 'Data logging has been started'
        }, broadcast=True)
        
    except Exception as e:
        logger.error(f"Error starting logging: {e}")
        emit('error', {'message': 'Failed to start logging'})

@websocket_bp.route('/stop_logging')
def handle_stop_logging():
    """Stop data logging"""
    try:
        data_logger = current_app.data_logger
        data_logger.stop_logging()
        
        emit('logging_stopped', {
            'message': 'Data logging stopped',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Broadcast to all clients
        emit('system_update', {
            'type': 'logging_stopped',
            'message': 'Data logging has been stopped'
        }, broadcast=True)
        
    except Exception as e:
        logger.error(f"Error stopping logging: {e}")
        emit('error', {'message': 'Failed to stop logging'})

@websocket_bp.route('/start_video')
def handle_start_video():
    """Start video streaming"""
    try:
        video_streamer = current_app.video_streamer
        video_streamer.start_streaming()
        
        emit('video_started', {
            'message': 'Video streaming started',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Broadcast to all clients
        emit('system_update', {
            'type': 'video_started',
            'message': 'Video streaming has been started'
        }, broadcast=True)
        
    except Exception as e:
        logger.error(f"Error starting video: {e}")
        emit('error', {'message': 'Failed to start video streaming'})

@websocket_bp.route('/stop_video')
def handle_stop_video():
    """Stop video streaming"""
    try:
        video_streamer = current_app.video_streamer
        video_streamer.stop_streaming()
        
        emit('video_stopped', {
            'message': 'Video streaming stopped',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Broadcast to all clients
        emit('system_update', {
            'type': 'video_stopped',
            'message': 'Video streaming has been stopped'
        }, broadcast=True)
        
    except Exception as e:
        logger.error(f"Error stopping video: {e}")
        emit('error', {'message': 'Failed to stop video streaming'})

@websocket_bp.route('/ping')
def handle_ping():
    """Handle ping for connection testing"""
    emit('pong', {
        'timestamp': datetime.utcnow().isoformat(),
        'server_time': datetime.utcnow().timestamp()
    })

# Global event handlers for broadcasting updates
def broadcast_telemetry_update(telemetry_data):
    """Broadcast telemetry update to all connected clients"""
    try:
        current_app.socketio.emit('telemetry_update', {
            'data': telemetry_data,
            'timestamp': datetime.utcnow().isoformat()
        }, broadcast=True)
    except Exception as e:
        logger.error(f"Error broadcasting telemetry: {e}")

def broadcast_position_update(position_data):
    """Broadcast position update to all connected clients"""
    try:
        current_app.socketio.emit('position_update', {
            'data': position_data,
            'timestamp': datetime.utcnow().isoformat()
        }, broadcast=True)
    except Exception as e:
        logger.error(f"Error broadcasting position: {e}")

def broadcast_battery_update(battery_data):
    """Broadcast battery update to all connected clients"""
    try:
        current_app.socketio.emit('battery_update', {
            'data': battery_data,
            'timestamp': datetime.utcnow().isoformat()
        }, broadcast=True)
    except Exception as e:
        logger.error(f"Error broadcasting battery: {e}")

def broadcast_system_alert(alert_type, message, severity='INFO'):
    """Broadcast system alert to all connected clients"""
    try:
        current_app.socketio.emit('system_alert', {
            'type': alert_type,
            'message': message,
            'severity': severity,
            'timestamp': datetime.utcnow().isoformat()
        }, broadcast=True)
    except Exception as e:
        logger.error(f"Error broadcasting alert: {e}")
