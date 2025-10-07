"""
MAVLink Handler for communication with Pixhawk/ArduSub
Handles servo control and telemetry data
"""

import asyncio
import logging
from mavsdk import System
import threading
import time
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class MAVLinkHandler:
    """Handles MAVLink communication with the rover's flight controller"""
    
    def __init__(self, socketio):
        self.socketio = socketio
        self.drone = System()
        self.connected = False
        self.telemetry_data = {}
        self.loop = None
        self.thread = None
        
        # Servo channel mappings (ArduSub)
        self.servo_channels = {
            'syringe1': 9,
            'syringe2': 10,
            'robotic_arm': 11,
            'additional_actuator': 12
        }
        
        # PWM values for servo control
        self.pwm_values = {
            'min': 1100,
            'neutral': 1500,
            'max': 1900,
            'syringe_trigger': 1800,
            'arm_open': 1900,
            'arm_close': 1100
        }
    
    async def connect(self, connection_string="udp://:14540"):
        """Connect to the flight controller"""
        try:
            await self.drone.connect(system_address=connection_string)
            logger.info(f"Connecting to drone at {connection_string}")
            
            # Wait for connection
            async for state in self.drone.core.connection_state():
                if state.is_connected:
                    logger.info("Connected to flight controller")
                    self.connected = True
                    break
                    
        except Exception as e:
            logger.error(f"Failed to connect to flight controller: {e}")
            self.connected = False
    
    def start_telemetry_monitoring(self):
        """Start telemetry monitoring in background thread"""
        if self.thread and self.thread.is_alive():
            return
            
        self.thread = threading.Thread(target=self._run_telemetry_loop)
        self.thread.daemon = True
        self.thread.start()
    
    def _run_telemetry_loop(self):
        """Run telemetry monitoring loop"""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._monitor_telemetry())
    
    async def _monitor_telemetry(self):
        """Monitor telemetry data and broadcast to web clients"""
        if not self.connected:
            await self.connect()
        
        try:
            # Monitor position
            async for position in self.drone.telemetry.position():
                self.telemetry_data['position'] = {
                    'latitude': position.latitude_deg,
                    'longitude': position.longitude_deg,
                    'depth': -position.relative_altitude_m,  # Depth is negative altitude
                    'heading': position.absolute_altitude_m
                }
                
                # Broadcast to web clients
                self.socketio.emit('position_update', self.telemetry_data['position'])
                
        except Exception as e:
            logger.error(f"Error monitoring position: {e}")
        
        try:
            # Monitor battery
            async for battery in self.drone.telemetry.battery():
                self.telemetry_data['battery'] = {
                    'voltage': battery.voltage_v,
                    'remaining': battery.remaining_percent
                }
                
                # Broadcast to web clients
                self.socketio.emit('battery_update', self.telemetry_data['battery'])
                
        except Exception as e:
            logger.error(f"Error monitoring battery: {e}")
        
        try:
            # Monitor flight mode
            async for flight_mode in self.drone.telemetry.flight_mode():
                self.telemetry_data['flight_mode'] = str(flight_mode)
                
                # Broadcast to web clients
                self.socketio.emit('flight_mode_update', {'mode': str(flight_mode)})
                
        except Exception as e:
            logger.error(f"Error monitoring flight mode: {e}")
    
    async def trigger_syringe(self, syringe_number: int, duration: float = 2.0):
        """Trigger syringe for sample collection"""
        if not self.connected:
            raise Exception("Not connected to flight controller")
        
        channel = self.servo_channels[f'syringe{syringe_number}']
        pwm_value = self.pwm_values['syringe_trigger']
        
        try:
            # Send servo command using the correct MAVSDK API
            await self.drone.action.set_actuator(channel, pwm_value)
            logger.info(f"Triggered syringe {syringe_number} for {duration}s")
            
            # Wait for duration
            await asyncio.sleep(duration)
            
            # Return to neutral
            await self.drone.action.set_actuator(channel, self.pwm_values['neutral'])
            logger.info(f"Syringe {syringe_number} returned to neutral")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to trigger syringe {syringe_number}: {e}")
            return False
    
    async def control_robotic_arm(self, action: str):
        """Control robotic arm (open/close)"""
        if not self.connected:
            raise Exception("Not connected to flight controller")
        
        channel = self.servo_channels['robotic_arm']
        
        if action == 'open':
            pwm_value = self.pwm_values['arm_open']
        elif action == 'close':
            pwm_value = self.pwm_values['arm_close']
        else:
            raise ValueError("Action must be 'open' or 'close'")
        
        try:
            await self.drone.action.set_actuator(channel, pwm_value)
            logger.info(f"Robotic arm {action} command sent")
            return True
            
        except Exception as e:
            logger.error(f"Failed to control robotic arm: {e}")
            return False
    
    async def control_lights(self, state: str):
        """Control additional actuator (lights)"""
        if not self.connected:
            raise Exception("Not connected to flight controller")
        
        channel = self.servo_channels['additional_actuator']
        
        if state == 'on':
            pwm_value = self.pwm_values['max']
        elif state == 'off':
            pwm_value = self.pwm_values['min']
        else:
            raise ValueError("State must be 'on' or 'off'")
        
        try:
            await self.drone.action.set_actuator(channel, pwm_value)
            logger.info(f"Lights {state} command sent")
            return True
            
        except Exception as e:
            logger.error(f"Failed to control lights: {e}")
            return False
    
    def is_connected(self):
        """Check if connected to flight controller"""
        return self.connected
    
    def get_telemetry(self):
        """Get current telemetry data"""
        return self.telemetry_data
    
    def disconnect(self):
        """Disconnect from flight controller"""
        if self.connected and self.loop:
            self.loop.call_soon_threadsafe(self._async_disconnect)
    
    async def _async_disconnect(self):
        """Async disconnect"""
        try:
            # For underwater rover, we don't need to land
            # Just disconnect from the flight controller
            self.connected = False
            logger.info("Disconnected from flight controller")
        except Exception as e:
            logger.error(f"Error during disconnect: {e}")
