# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Setup (1 minute)
```bash
# Navigate to project directory
cd final_water_demand

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Train Models (10 minutes)
```bash
# Run the complete pipeline
python main.py
```

This will:
- Generate dataset
- Train ML models
- Train LSTM model
- Run IoT simulation
- Generate forecasts and alerts
- Save trained models

### Step 3: Launch Dashboard (1 minute)
```bash
# Open another terminal in the project directory
streamlit run dashboard/dashboard.py
```

Dashboard will open at: http://localhost:8501

## 📊 Dashboard Pages

1. **Overview** - System metrics and zone status
2. **Live IoT Data** - Real-time sensor readings
3. **Demand Forecasting** - 7 & 30-day predictions
4. **ML vs LSTM** - Model comparison
5. **Decision Support** - Alerts and recommendations
6. **Analytics** - Historical trends

## 🧪 Test Individual Components

### Test Data Generation
```python
from data.dataset_generator import generate_water_demand_dataset
df = generate_water_demand_dataset(days=30)
print(df.head())
```

### Test ML Models
```python
from models.ml_models import MLModelsTrainer
from preprocessing.data_processor import DataProcessor

processor = DataProcessor()
processor.preprocess_full_pipeline('data/water_consumption.csv')

trainer = MLModelsTrainer()
X_train = processor.processed_data['df_ml_train'][['population', 'rainfall', 'temperature', 'season_encoded', 'hour']]
y_train = processor.processed_data['df_ml_train']['water_usage']

trainer.train(X_train.values, y_train.values)
```

### Test LSTM Model
```python
from lstm.lstm_model import LSTMForecaster
lstm = LSTMForecaster(sequence_length=7)
lstm.build_model((7, 1))
# lstm.train(X_train, y_train)
forecast = lstm.forecast(X_test[0], steps=7)
print(f"7-day forecast: {forecast}")
```

### Test IoT Simulator
```python
from iot.iot_simulator import IoTSimulator

iot = IoTSimulator(zones=['North', 'South', 'East', 'West', 'Central'])
iot.start()

import time
time.sleep(10)  # Let it collect data

data = iot.get_latest_data()
print(data)

iot.stop()
```

### Test Decision Support System
```python
from decision_support.dss import DecisionSupportSystem

dss = DecisionSupportSystem(supply_capacity=5000)

# Check demand vs supply
analysis = dss.check_demand_vs_supply(
    current_demand=4000,
    forecasted_demand=4500
)

# Generate alert
alert = dss.generate_alert(analysis, zone='Central')
print(alert)

# Get rationing plan
rationing = dss.suggest_rationing_plan(
    forecasted_utilization=78
)
print(f"Plan: {rationing['rationing_plan']}")
```

## 🐛 Common Issues & Solutions

### Issue: TensorFlow slow/memory error
**Solution:** 
```bash
pip install tensorflow-cpu  # Use CPU version
```

### Issue: Port 8501 already in use
**Solution:**
```bash
streamlit run dashboard/dashboard.py --server.port 8502
```

### Issue: Module not found error
**Solution:**
```bash
# Make sure you're in the project root directory
cd final_water_demand

# And virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### Issue: GPU not detected
**Solution:**
TensorFlow will automatically use CPU. This is fine for development.

## 📁 File Locations

- **Generated Dataset**: `data/water_consumption.csv`
- **Trained Models**: 
  - `models/ml_models_lr.pkl` (Linear Regression)
  - `models/ml_models_rf.pkl` (Random Forest)
  - `models/lstm_model.h5` (LSTM)
- **Logs**: `logs/app_*.log`
- **Configuration**: `utils/config.py`

## 🔧 Customization

### Change Supply Capacity
Edit `utils/config.py`:
```python
WATER_SUPPLY_CAPACITY = 4000  # Change from 5000
```

### Change Alert Thresholds
Edit `utils/config.py`:
```python
CRITICAL_THRESHOLD = 0.85  # From 0.90
WARNING_THRESHOLD = 0.70   # From 0.75
```

### Change LSTM Training
Edit `utils/config.py`:
```python
LSTM_EPOCHS = 100  # From 50
LSTM_BATCH_SIZE = 16  # From 32
```

## 📈 Expected Output

When running `python main.py`, you should see:

```
============================================================
STEP 1: Generating Water Demand Dataset
============================================================
Dataset saved to data/water_consumption.csv
Shape: (8760, 8)

============================================================
STEP 2: Data Preprocessing
============================================================
Loaded data shape: (8760, 8)
Preprocessing complete!
Train samples: 7008
Test samples: 1752
LSTM train sequences: 6001
LSTM test sequences: 1745

============================================================
STEP 3: Training ML Models
============================================================
Training Linear Regression model...
✓ Linear Regression trained
Training Random Forest model...
✓ Random Forest trained

==================================================
MODEL EVALUATION RESULTS
==================================================

Linear Regression:
  MAE:  128.5432
  RMSE: 187.2341

Random Forest:
  MAE:  94.3214
  RMSE: 142.8765
==================================================

[... continues with LSTM training ...]

============================================================
STEP 8: Running Complete System
============================================================
IoT Simulator started
Collecting IoT data for 30 seconds...

Generating forecasts...

North Zone Forecast:
  ML Forecast: 3456.78
  LSTM Forecast: 3389.45
  Ensemble Forecast: 3423.12

[... continues for other zones ...]

============================================================
STEP 9: Saving Models
============================================================
Linear Regression saved to models/ml_models_lr.pkl
Random Forest saved to models/ml_models_rf.pkl
LSTM model saved to models/lstm_model.h5

█████████████████████████████████████████████████████████
█ SYSTEM SUCCESSFULLY INITIALIZED AND TESTED             █
█████████████████████████████████████████████████████████

To launch the dashboard, run:
  streamlit run dashboard/dashboard.py
```

## ✅ You're Done!

Your complete AI-driven water demand forecasting system is ready. 

**Next Steps:**
1. Explore the dashboard
2. Try different forecasting horizons
3. Test the decision support system
4. Modify thresholds and parameters
5. Deploy to production if needed

Happy forecasting! 💧
