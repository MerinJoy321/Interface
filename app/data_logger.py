"""
Data Logger Module
Handles GPS, telemetry, and sample collection logging
"""

import sqlite3
import json
import logging
import time
from datetime import datetime
from typing import Dict, List, Optional
import os

logger = logging.getLogger(__name__)

class DataLogger:
    """Handles data logging for GPS, telemetry, and sample collection"""
    
    def __init__(self, db_path: str = "rover_data.db"):
        self.db_path = db_path
        self.logging = False
        self.connection = None
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with required tables"""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = self.connection.cursor()
            
            # Create telemetry table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS telemetry (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    latitude REAL,
                    longitude REAL,
                    depth REAL,
                    heading REAL,
                    battery_voltage REAL,
                    battery_remaining REAL,
                    flight_mode TEXT,
                    temperature REAL,
                    pressure REAL
                )
            ''')
            
            # Create sample collection table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS samples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    sample_id TEXT UNIQUE,
                    latitude REAL,
                    longitude REAL,
                    depth REAL,
                    syringe_number INTEGER,
                    volume_collected REAL,
                    water_temperature REAL,
                    ph_level REAL,
                    notes TEXT
                )
            ''')
            
            # Create mission waypoints table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS waypoints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    waypoint_id TEXT,
                    latitude REAL,
                    longitude REAL,
                    depth REAL,
                    action TEXT,
                    completed BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Create system events table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    event_type TEXT,
                    event_data TEXT,
                    severity TEXT DEFAULT 'INFO'
                )
            ''')
            
            self.connection.commit()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
    
    def start_logging(self):
        """Start data logging"""
        self.logging = True
        logger.info("Data logging started")
    
    def stop_logging(self):
        """Stop data logging"""
        self.logging = False
        if self.connection:
            self.connection.close()
        logger.info("Data logging stopped")
    
    def log_telemetry(self, telemetry_data: Dict):
        """Log telemetry data"""
        if not self.logging or not self.connection:
            return
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO telemetry 
                (latitude, longitude, depth, heading, battery_voltage, 
                 battery_remaining, flight_mode, temperature, pressure)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                telemetry_data.get('latitude'),
                telemetry_data.get('longitude'),
                telemetry_data.get('depth'),
                telemetry_data.get('heading'),
                telemetry_data.get('battery_voltage'),
                telemetry_data.get('battery_remaining'),
                telemetry_data.get('flight_mode'),
                telemetry_data.get('temperature'),
                telemetry_data.get('pressure')
            ))
            self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to log telemetry: {e}")
    
    def log_sample_collection(self, sample_data: Dict):
        """Log sample collection event"""
        if not self.logging or not self.connection:
            return
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO samples 
                (sample_id, latitude, longitude, depth, syringe_number, 
                 volume_collected, water_temperature, ph_level, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                sample_data.get('sample_id'),
                sample_data.get('latitude'),
                sample_data.get('longitude'),
                sample_data.get('depth'),
                sample_data.get('syringe_number'),
                sample_data.get('volume_collected'),
                sample_data.get('water_temperature'),
                sample_data.get('ph_level'),
                sample_data.get('notes')
            ))
            self.connection.commit()
            logger.info(f"Sample collection logged: {sample_data.get('sample_id')}")
            
        except Exception as e:
            logger.error(f"Failed to log sample collection: {e}")
    
    def log_waypoint(self, waypoint_data: Dict):
        """Log mission waypoint"""
        if not self.logging or not self.connection:
            return
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO waypoints 
                (waypoint_id, latitude, longitude, depth, action, completed)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                waypoint_data.get('waypoint_id'),
                waypoint_data.get('latitude'),
                waypoint_data.get('longitude'),
                waypoint_data.get('depth'),
                waypoint_data.get('action'),
                waypoint_data.get('completed', False)
            ))
            self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to log waypoint: {e}")
    
    def log_event(self, event_type: str, event_data: Dict, severity: str = 'INFO'):
        """Log system event"""
        if not self.logging or not self.connection:
            return
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO events (event_type, event_data, severity)
                VALUES (?, ?, ?)
            ''', (event_type, json.dumps(event_data), severity))
            self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to log event: {e}")
    
    def get_telemetry_history(self, limit: int = 100) -> List[Dict]:
        """Get telemetry history"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM telemetry 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            
            return [dict(zip(columns, row)) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get telemetry history: {e}")
            return []
    
    def get_sample_history(self, limit: int = 50) -> List[Dict]:
        """Get sample collection history"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM samples 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            
            return [dict(zip(columns, row)) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get sample history: {e}")
            return []
    
    def get_waypoints(self) -> List[Dict]:
        """Get all waypoints"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM waypoints ORDER BY timestamp ASC')
            
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            
            return [dict(zip(columns, row)) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get waypoints: {e}")
            return []
    
    def export_data_csv(self, table_name: str, filename: str = None) -> str:
        """Export table data to CSV"""
        if not self.connection:
            raise Exception("Database not connected")
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"exports/{table_name}_{timestamp}.csv"
        
        # Create exports directory
        os.makedirs("exports", exist_ok=True)
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(f'SELECT * FROM {table_name}')
            
            # Write CSV
            import csv
            with open(filename, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write headers
                writer.writerow([description[0] for description in cursor.description])
                
                # Write data
                for row in cursor.fetchall():
                    writer.writerow(row)
            
            logger.info(f"Data exported to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Failed to export data: {e}")
            raise
    
    def is_logging(self):
        """Check if logging is active"""
        return self.logging
    
    def get_database_stats(self) -> Dict:
        """Get database statistics"""
        if not self.connection:
            return {}
        
        try:
            cursor = self.connection.cursor()
            stats = {}
            
            # Count records in each table
            tables = ['telemetry', 'samples', 'waypoints', 'events']
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                stats[f'{table}_count'] = cursor.fetchone()[0]
            
            # Get database file size
            if os.path.exists(self.db_path):
                stats['database_size_mb'] = os.path.getsize(self.db_path) / (1024 * 1024)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get database stats: {e}")
            return {}
