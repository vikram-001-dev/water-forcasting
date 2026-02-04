"""
Generate realistic urban water consumption dataset
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_water_demand_dataset(days=365, zones=None):
    """
    Generate realistic urban water consumption dataset
    
    Args:
        days: Number of days to generate
        zones: List of zone names
        
    Returns:
        DataFrame with water consumption data
    """
    if zones is None:
        zones = ['North', 'South', 'East', 'West', 'Central']
    
    np.random.seed(42)
    data = []
    start_date = datetime(2022, 1, 1)
    
    for day_offset in range(days):
        current_date = start_date + timedelta(days=day_offset)
        month = current_date.month
        hour = current_date.hour
        day_of_week = current_date.weekday()
        
        # Seasonal patterns
        if month in [12, 1, 2]:
            season = 'Winter'
            base_temp = 10 + np.random.normal(0, 3)
        elif month in [3, 4, 5]:
            season = 'Spring'
            base_temp = 15 + np.random.normal(0, 3)
        elif month in [6, 7, 8]:
            season = 'Summer'
            base_temp = 28 + np.random.normal(0, 4)
        else:
            season = 'Autumn'
            base_temp = 18 + np.random.normal(0, 3)
        
        # Rainfall pattern
        rainfall = max(0, np.random.gamma(shape=2, scale=5))
        
        # Temperature variation
        temperature = base_temp + 5 * np.sin(hour * np.pi / 12)
        temperature = np.clip(temperature, -10, 45)
        
        # Daily and hourly patterns
        daily_pattern = 1 + 0.5 * np.sin((hour - 6) * np.pi / 12)  # Peak at noon
        weekly_pattern = 1.1 if day_of_week < 5 else 0.9  # More usage on weekdays
        
        for zone in zones:
            # Zone-specific population
            zone_population = {
                'North': 150000,
                'South': 200000,
                'East': 180000,
                'West': 170000,
                'Central': 250000
            }
            population = zone_population.get(zone, 100000)
            population += np.random.normal(0, population * 0.05)
            
            # Water usage calculation
            base_usage = population * 0.15  # 150 liters per person per day
            rainfall_factor = 1 - (rainfall / 100)  # Rain reduces usage
            rainfall_factor = max(0.7, rainfall_factor)
            
            water_usage = base_usage * daily_pattern * weekly_pattern * rainfall_factor
            water_usage *= (1 + np.random.normal(0, 0.1))  # Add noise
            water_usage = max(100, water_usage)
            
            data.append({
                'date': current_date,
                'hour': hour,
                'zone': zone,
                'population': max(50000, population),
                'rainfall': max(0, rainfall),
                'temperature': round(temperature, 1),
                'season': season,
                'water_usage': max(100, water_usage)
            })
    
    df = pd.DataFrame(data)
    return df

def save_dataset(df, filepath):
    """Save dataset to CSV"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"Dataset saved to {filepath}")
    print(f"Shape: {df.shape}")
    print(f"\nFirst few rows:\n{df.head()}")
    print(f"\nDataset info:\n{df.info()}")
    print(f"\nStatistics:\n{df.describe()}")

if __name__ == "__main__":
    from utils.config import DATASET_FILE, ZONES
    
    print("Generating water demand dataset...")
    df = generate_water_demand_dataset(days=365, zones=ZONES)
    save_dataset(df, DATASET_FILE)
    print("\nDataset generation complete!")
