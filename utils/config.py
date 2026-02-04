"""
Configuration module for Water Demand Forecasting System
"""
import os
from datetime import datetime

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# Dataset parameters
DATASET_FILE = os.path.join(DATA_DIR, 'water_consumption.csv')
ZONES = ['North', 'South', 'East', 'West', 'Central']
TRAIN_TEST_SPLIT = 0.8
VALIDATION_SPLIT = 0.1

# ML Model parameters
ML_MODELS_FILE = os.path.join(MODELS_DIR, 'ml_models.pkl')
SCALER_FILE = os.path.join(MODELS_DIR, 'scaler.pkl')

# LSTM parameters
LSTM_MODEL_FILE = os.path.join(MODELS_DIR, 'lstm_model.h5')
SEQUENCE_LENGTH = 7
FORECAST_DAYS_SHORT = 7
FORECAST_DAYS_LONG = 30
LSTM_EPOCHS = 50
LSTM_BATCH_SIZE = 32

# IoT parameters
IOT_UPDATE_INTERVAL = 5  # seconds
IOT_DATA_FILE = os.path.join(DATA_DIR, 'iot_data.csv')

# Decision Support System parameters
WATER_SUPPLY_CAPACITY = 5000  # liters per minute
CRITICAL_THRESHOLD = 0.90  # 90% of capacity
WARNING_THRESHOLD = 0.75   # 75% of capacity
ALERT_THRESHOLD = 0.60    # 60% of capacity

# Dashboard parameters
DASHBOARD_UPDATE_INTERVAL = 10  # seconds

# Logging
LOG_FILE = os.path.join(LOGS_DIR, f'app_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
LOG_LEVEL = 'INFO'

# ML Model targets
TARGET_COLUMN = 'water_usage'
FEATURE_COLUMNS = ['population', 'rainfall', 'temperature', 'season_encoded', 'hour']
