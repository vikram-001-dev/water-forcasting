"""
IoT Smart Water Meter Simulator with background threading
"""
import threading
import time
import pandas as pd
import numpy as np
from datetime import datetime
from queue import Queue

class SmartWaterMeter:
    """Simulate individual smart water meter with real-time data"""
    
    def __init__(self, zone_id, area_name, tank_capacity=100000):
        """
        Initialize smart water meter
        
        Args:
            zone_id: Unique zone identifier
            area_name: Name of the area
            tank_capacity: Tank capacity in liters
        """
        self.zone_id = zone_id
        self.area_name = area_name
        self.tank_capacity = tank_capacity
        self.current_level = tank_capacity * 0.8  # Start at 80%
        
        # Real-time metrics
        self.flow_rate = 0.0  # liters per minute
        self.daily_usage = 0.0  # liters
        self.timestamp = datetime.now()
        
    def read_sensors(self):
        """Simulate sensor readings"""
        # Simulate flow rate (0-500 L/min)
        hour = datetime.now().hour
        
        # Peak hours: 6-9 AM, 12-1 PM, 6-9 PM
        peak_hours = [6, 7, 8, 12, 18, 19, 20]
        base_flow = 300 if hour in peak_hours else 150
        
        self.flow_rate = max(0, base_flow + np.random.normal(0, 50))
        
        # Update tank level (inflow - outflow simulation)
        inflow = 200  # L/min from treatment plant
        outflow = self.flow_rate
        net_flow = (inflow - outflow) / 60  # Convert to liters per second
        
        self.current_level = max(0, min(self.tank_capacity, 
                                        self.current_level + net_flow))
        
        # Update daily usage
        self.daily_usage += self.flow_rate / 60  # Convert to hourly usage
        
        self.timestamp = datetime.now()
        
        return self.get_data()
    
    def get_data(self):
        """Get current meter data"""
        return {
            'zone_id': self.zone_id,
            'area_name': self.area_name,
            'timestamp': self.timestamp,
            'flow_rate': round(self.flow_rate, 2),
            'tank_level': round(self.current_level, 2),
            'tank_level_percent': round((self.current_level / self.tank_capacity) * 100, 2),
            'daily_usage': round(self.daily_usage, 2)
        }
    
    def reset_daily_usage(self):
        """Reset daily usage counter"""
        self.daily_usage = 0.0


class IoTSimulator:
    """Manage multiple smart water meters with background monitoring"""
    
    def __init__(self, zones, update_interval=5):
        """
        Initialize IoT simulator
        
        Args:
            zones: List of zone names
            update_interval: Update interval in seconds
        """
        self.zones = zones
        self.update_interval = update_interval
        self.meters = {}
        self.data_queue = Queue()
        self.running = False
        self.thread = None
        
        # Initialize meters for each zone
        for idx, zone in enumerate(zones):
            self.meters[zone] = SmartWaterMeter(
                zone_id=idx,
                area_name=zone,
                tank_capacity=100000
            )
        
        # History storage (last 1000 readings)
        self.data_history = []
        self.max_history = 1000
        
    def update_sensors(self):
        """Update all sensors and queue data"""
        current_readings = {}
        for zone, meter in self.meters.items():
            data = meter.read_sensors()
            current_readings[zone] = data
            self.data_history.append(data)
            
            # Keep history size manageable
            if len(self.data_history) > self.max_history:
                self.data_history.pop(0)
        
        self.data_queue.put(current_readings)
        return current_readings
    
    def _monitoring_loop(self):
        """Background thread monitoring loop"""
        while self.running:
            self.update_sensors()
            time.sleep(self.update_interval)
    
    def start(self):
        """Start background IoT monitoring"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._monitoring_loop, daemon=True)
            self.thread.start()
            print("IoT Simulator started in background")
    
    def stop(self):
        """Stop background IoT monitoring"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("IoT Simulator stopped")
    
    def get_latest_data(self):
        """Get latest readings for all zones"""
        latest = {}
        for zone, meter in self.meters.items():
            latest[zone] = meter.get_data()
        return latest
    
    def get_data_queue(self):
        """Get reference to data queue"""
        return self.data_queue
    
    def get_zone_status(self, zone):
        """Get status of specific zone"""
        if zone in self.meters:
            return self.meters[zone].get_data()
        return None
    
    def export_to_dataframe(self, limit=None):
        """Export collected data to DataFrame"""
        data = self.data_history if limit is None else self.data_history[-limit:]
        if data:
            return pd.DataFrame(data)
        return pd.DataFrame()
    
    def get_summary_statistics(self):
        """Get summary statistics for all zones"""
        summary = {}
        for zone, meter in self.meters.items():
            data = meter.get_data()
            summary[zone] = {
                'current_flow_rate': data['flow_rate'],
                'tank_level': data['tank_level'],
                'tank_level_percent': data['tank_level_percent'],
                'daily_usage': data['daily_usage']
            }
        return summary
