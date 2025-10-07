"""
REST API Routes
Provides endpoints for telemetry, data logging, and system control
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)
api_bp = Blueprint('api', __name__)

@api_bp.route('/telemetry/current', methods=['GET'])
def get_current_telemetry():
    """Get current telemetry data"""
    try:
        mavlink_handler = current_app.mavlink_handler
        telemetry = mavlink_handler.get_telemetry()
        
        return jsonify({
            'success': True,
            'data': telemetry,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting telemetry: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/telemetry/battery', methods=['GET'])
def get_battery_status():
    """Get battery status"""
    try:
        mavlink_handler = current_app.mavlink_handler
        telemetry = mavlink_handler.get_telemetry()
        battery_data = telemetry.get('battery', {})
        
        return jsonify({
            'success': True,
            'data': battery_data,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting battery status: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/telemetry/position', methods=['GET'])
def get_position():
    """Get current position"""
    try:
        mavlink_handler = current_app.mavlink_handler
        telemetry = mavlink_handler.get_telemetry()
        position_data = telemetry.get('position', {})
        
        return jsonify({
            'success': True,
            'data': position_data,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting position: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/logs/samples', methods=['GET'])
def get_sample_logs():
    """Get sample collection logs"""
    try:
        data_logger = current_app.data_logger
        limit = request.args.get('limit', 50, type=int)
        samples = data_logger.get_sample_history(limit)
        
        return jsonify({
            'success': True,
            'data': samples,
            'count': len(samples)
        })
    except Exception as e:
        logger.error(f"Error getting sample logs: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/logs/sample', methods=['POST'])
def log_sample():
    """Log sample collection event"""
    try:
        data = request.get_json()
        
        # Generate unique sample ID if not provided
        if 'sample_id' not in data:
            data['sample_id'] = f"SAMPLE_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Add timestamp
        data['timestamp'] = datetime.utcnow().isoformat()
        
        data_logger = current_app.data_logger
        data_logger.log_sample_collection(data)
        
        return jsonify({
            'success': True,
            'message': 'Sample logged successfully',
            'sample_id': data['sample_id']
        })
    except Exception as e:
        logger.error(f"Error logging sample: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/logs/telemetry', methods=['GET'])
def get_telemetry_logs():
    """Get telemetry logs"""
    try:
        data_logger = current_app.data_logger
        limit = request.args.get('limit', 100, type=int)
        telemetry = data_logger.get_telemetry_history(limit)
        
        return jsonify({
            'success': True,
            'data': telemetry,
            'count': len(telemetry)
        })
    except Exception as e:
        logger.error(f"Error getting telemetry logs: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/waypoints', methods=['GET'])
def get_waypoints():
    """Get mission waypoints"""
    try:
        data_logger = current_app.data_logger
        waypoints = data_logger.get_waypoints()
        
        return jsonify({
            'success': True,
            'data': waypoints,
            'count': len(waypoints)
        })
    except Exception as e:
        logger.error(f"Error getting waypoints: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/waypoints', methods=['POST'])
def add_waypoint():
    """Add mission waypoint"""
    try:
        data = request.get_json()
        
        # Generate waypoint ID if not provided
        if 'waypoint_id' not in data:
            data['waypoint_id'] = f"WP_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        data_logger = current_app.data_logger
        data_logger.log_waypoint(data)
        
        return jsonify({
            'success': True,
            'message': 'Waypoint added successfully',
            'waypoint_id': data['waypoint_id']
        })
    except Exception as e:
        logger.error(f"Error adding waypoint: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/export/<table_name>', methods=['GET'])
def export_data(table_name):
    """Export data to CSV"""
    try:
        data_logger = current_app.data_logger
        filename = data_logger.export_data_csv(table_name)
        
        return jsonify({
            'success': True,
            'message': f'Data exported successfully',
            'filename': filename
        })
    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/status', methods=['GET'])
def get_system_status():
    """Get system status"""
    try:
        mavlink_handler = current_app.mavlink_handler
        video_streamer = current_app.video_streamer
        data_logger = current_app.data_logger
        
        status = {
            'mavlink_connected': mavlink_handler.is_connected(),
            'video_streaming': video_streamer.is_streaming(),
            'data_logging': data_logger.is_logging(),
            'camera_status': video_streamer.get_camera_status(),
            'database_stats': data_logger.get_database_stats(),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/config', methods=['GET'])
def get_config():
    """Get system configuration"""
    try:
        config = {
            'servo_channels': {
                'syringe1': 9,
                'syringe2': 10,
                'robotic_arm': 11,
                'additional_actuator': 12
            },
            'pwm_values': {
                'min': 1100,
                'neutral': 1500,
                'max': 1900,
                'syringe_trigger': 1800,
                'arm_open': 1900,
                'arm_close': 1100
            },
            'camera_configs': {
                'front_camera': {
                    'index': 0,
                    'width': 640,
                    'height': 480,
                    'fps': 30
                },
                'bottom_camera': {
                    'index': 1,
                    'width': 640,
                    'height': 480,
                    'fps': 30
                }
            }
        }
        
        return jsonify({
            'success': True,
            'data': config
        })
    except Exception as e:
        logger.error(f"Error getting config: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
