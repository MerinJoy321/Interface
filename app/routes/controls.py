"""
Control Routes
Handles actuator control commands for syringes, robotic arm, and lights
"""

from flask import Blueprint, request, jsonify, current_app
import logging
import asyncio
import threading
from datetime import datetime

logger = logging.getLogger(__name__)
controls_bp = Blueprint('controls', __name__)

def run_async_command(coro):
    """Run async command in new event loop"""
    def run_in_thread():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(coro)
    
    thread = threading.Thread(target=run_in_thread)
    thread.start()
    thread.join(timeout=10)  # 10 second timeout
    return thread.is_alive()

@controls_bp.route('/syringe1/trigger', methods=['POST'])
def trigger_syringe1():
    """Trigger syringe 1 for sample collection"""
    try:
        data = request.get_json() or {}
        duration = data.get('duration', 2.0)
        
        mavlink_handler = current_app.mavlink_handler
        
        # Run async command
        def trigger():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.trigger_syringe(1, duration)
            )
        
        thread = threading.Thread(target=trigger)
        thread.start()
        thread.join(timeout=10)
        
        if thread.is_alive():
            return jsonify({
                'success': False,
                'error': 'Command timeout'
            }), 408
        
        # Log the action
        data_logger = current_app.data_logger
        data_logger.log_event('syringe_trigger', {
            'syringe_number': 1,
            'duration': duration,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': f'Syringe 1 triggered for {duration}s'
        })
        
    except Exception as e:
        logger.error(f"Error triggering syringe 1: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/syringe2/trigger', methods=['POST'])
def trigger_syringe2():
    """Trigger syringe 2 for sample collection"""
    try:
        data = request.get_json() or {}
        duration = data.get('duration', 2.0)
        
        mavlink_handler = current_app.mavlink_handler
        
        # Run async command
        def trigger():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.trigger_syringe(2, duration)
            )
        
        thread = threading.Thread(target=trigger)
        thread.start()
        thread.join(timeout=10)
        
        if thread.is_alive():
            return jsonify({
                'success': False,
                'error': 'Command timeout'
            }), 408
        
        # Log the action
        data_logger = current_app.data_logger
        data_logger.log_event('syringe_trigger', {
            'syringe_number': 2,
            'duration': duration,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': f'Syringe 2 triggered for {duration}s'
        })
        
    except Exception as e:
        logger.error(f"Error triggering syringe 2: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/arm/open', methods=['POST'])
def open_robotic_arm():
    """Open robotic arm"""
    try:
        mavlink_handler = current_app.mavlink_handler
        
        # Run async command
        def control_arm():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.control_robotic_arm('open')
            )
        
        thread = threading.Thread(target=control_arm)
        thread.start()
        thread.join(timeout=5)
        
        if thread.is_alive():
            return jsonify({
                'success': False,
                'error': 'Command timeout'
            }), 408
        
        # Log the action
        data_logger = current_app.data_logger
        data_logger.log_event('arm_control', {
            'action': 'open',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': 'Robotic arm opened'
        })
        
    except Exception as e:
        logger.error(f"Error opening robotic arm: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/arm/close', methods=['POST'])
def close_robotic_arm():
    """Close robotic arm"""
    try:
        mavlink_handler = current_app.mavlink_handler
        
        # Run async command
        def control_arm():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.control_robotic_arm('close')
            )
        
        thread = threading.Thread(target=control_arm)
        thread.start()
        thread.join(timeout=5)
        
        if thread.is_alive():
            return jsonify({
                'success': False,
                'error': 'Command timeout'
            }), 408
        
        # Log the action
        data_logger = current_app.data_logger
        data_logger.log_event('arm_control', {
            'action': 'close',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': 'Robotic arm closed'
        })
        
    except Exception as e:
        logger.error(f"Error closing robotic arm: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/lights/on', methods=['POST'])
def turn_lights_on():
    """Turn lights on"""
    try:
        mavlink_handler = current_app.mavlink_handler
        
        # Run async command
        def control_lights():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.control_lights('on')
            )
        
        thread = threading.Thread(target=control_lights)
        thread.start()
        thread.join(timeout=5)
        
        if thread.is_alive():
            return jsonify({
                'success': False,
                'error': 'Command timeout'
            }), 408
        
        # Log the action
        data_logger = current_app.data_logger
        data_logger.log_event('light_control', {
            'action': 'on',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': 'Lights turned on'
        })
        
    except Exception as e:
        logger.error(f"Error turning lights on: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/lights/off', methods=['POST'])
def turn_lights_off():
    """Turn lights off"""
    try:
        mavlink_handler = current_app.mavlink_handler
        
        # Run async command
        def control_lights():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.control_lights('off')
            )
        
        thread = threading.Thread(target=control_lights)
        thread.start()
        thread.join(timeout=5)
        
        if thread.is_alive():
            return jsonify({
                'success': False,
                'error': 'Command timeout'
            }), 408
        
        # Log the action
        data_logger = current_app.data_logger
        data_logger.log_event('light_control', {
            'action': 'off',
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': 'Lights turned off'
        })
        
    except Exception as e:
        logger.error(f"Error turning lights off: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/emergency/stop', methods=['POST'])
def emergency_stop():
    """Emergency stop all operations"""
    try:
        # Log emergency stop
        data_logger = current_app.data_logger
        data_logger.log_event('emergency_stop', {
            'timestamp': datetime.utcnow().isoformat(),
            'reason': 'Manual emergency stop'
        }, 'CRITICAL')
        
        # Stop video streaming
        video_streamer = current_app.video_streamer
        video_streamer.stop_streaming()
        
        # Disconnect MAVLink
        mavlink_handler = current_app.mavlink_handler
        mavlink_handler.disconnect()
        
        return jsonify({
            'success': True,
            'message': 'Emergency stop activated - all systems stopped'
        })
        
    except Exception as e:
        logger.error(f"Error during emergency stop: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@controls_bp.route('/test/connection', methods=['POST'])
def test_connection():
    """Test MAVLink connection"""
    try:
        mavlink_handler = current_app.mavlink_handler
        
        # Run async connection test
        def test_conn():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                mavlink_handler.connect()
            )
        
        thread = threading.Thread(target=test_conn)
        thread.start()
        thread.join(timeout=10)
        
        connected = mavlink_handler.is_connected()
        
        return jsonify({
            'success': True,
            'connected': connected,
            'message': 'Connection test completed'
        })
        
    except Exception as e:
        logger.error(f"Error testing connection: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
