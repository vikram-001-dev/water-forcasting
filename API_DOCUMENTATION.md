# API Documentation

## Module Overview

### 1. data.dataset_generator

Generate realistic water consumption data.

```python
from data.dataset_generator import generate_water_demand_dataset, save_dataset

# Generate dataset
df = generate_water_demand_dataset(days=365, zones=['North', 'South', 'East', 'West', 'Central'])

# Save to CSV
save_dataset(df, 'data/water_consumption.csv')
```

**Functions:**

#### `generate_water_demand_dataset(days=365, zones=None) -> DataFrame`
Generate realistic water demand dataset with seasonal and daily patterns.

**Parameters:**
- `days` (int): Number of days to generate (default: 365)
- `zones` (list): List of zone names (default: 5 zones)

**Returns:** DataFrame with columns:
- `date`: datetime
- `hour`: 0-23
- `zone`: Zone name
- `population`: Zone population
- `rainfall`: Daily rainfall (mm)
- `temperature`: Hour temperature (°C)
- `season`: Season name
- `water_usage`: Water demand (L)

---

### 2. preprocessing.data_processor

Data preprocessing and preparation.

```python
from preprocessing.data_processor import DataProcessor

processor = DataProcessor()
processed_data = processor.preprocess_full_pipeline('data/water_consumption.csv')
```

**Class: DataProcessor**

#### `load_data(filepath) -> DataFrame`
Load CSV dataset.

#### `handle_missing_values(df) -> DataFrame`
Handle missing values with mean/mode imputation.

#### `encode_categorical_features(df, fit=True) -> DataFrame`
Encode categorical features (Season → numeric).

#### `normalize_features(df, features, fit=True) -> DataFrame`
Normalize numeric features using MinMaxScaler.

#### `create_time_series_data(df, sequence_length=7, target_column='water_usage') -> (X, y)`
Create sequences for LSTM training.

**Returns:**
- `X`: Array of shape (n_sequences, sequence_length, 1)
- `y`: Array of shape (n_sequences, 1)

#### `preprocess_full_pipeline(filepath, test_size=0.2, sequence_length=7) -> dict`
Execute complete preprocessing pipeline.

**Returns:** Dictionary with keys:
- `df_full`: Full processed DataFrame
- `df_ml_train`, `df_ml_test`: ML train/test splits
- `X_lstm_train`, `X_lstm_test`: LSTM sequences
- `y_lstm_train`, `y_lstm_test`: LSTM targets
- `scaler`: Fitted scaler
- `season_encoder`: Fitted encoder

#### `save_preprocessors(scaler_path, encoder_path)`
Save scaler and encoder for inference.

#### `load_preprocessors(scaler_path, encoder_path)`
Load saved preprocessors.

---

### 3. iot.iot_simulator

IoT smart water meter simulation.

```python
from iot.iot_simulator import IoTSimulator

iot = IoTSimulator(zones=['North', 'South', 'East', 'West', 'Central'], update_interval=5)
iot.start()  # Background monitoring

data = iot.get_latest_data()
iot.stop()
```

**Class: SmartWaterMeter**

#### `__init__(zone_id, area_name, tank_capacity=100000)`
Initialize single meter.

#### `read_sensors() -> dict`
Simulate sensor readings and update state.

#### `get_data() -> dict`
Get current meter data:
- `zone_id`, `area_name`
- `timestamp`
- `flow_rate`: L/min
- `tank_level`: Liters
- `tank_level_percent`: %
- `daily_usage`: Liters

#### `reset_daily_usage()`
Reset daily usage counter.

**Class: IoTSimulator**

#### `__init__(zones, update_interval=5)`
Initialize multi-zone simulator.

#### `start()`
Start background monitoring in separate thread.

#### `stop()`
Stop background monitoring.

#### `get_latest_data() -> dict`
Get current readings for all zones.

#### `get_data_queue() -> Queue`
Get queue for async data access.

#### `get_zone_status(zone) -> dict`
Get specific zone status.

#### `export_to_dataframe(limit=None) -> DataFrame`
Export collected data to DataFrame.

#### `get_summary_statistics() -> dict`
Get summary stats for all zones.

---

### 4. models.ml_models

Machine Learning models.

```python
from models.ml_models import MLModelsTrainer

trainer = MLModelsTrainer()
trainer.train(X_train, y_train)
results = trainer.evaluate(X_test, y_test)
predictions = trainer.predict_ensemble(X)
```

**Class: MLModelsTrainer**

#### `train(X_train, y_train)`
Train Linear Regression and Random Forest.

#### `predict_lr(X) -> array`
Linear Regression prediction.

#### `predict_rf(X) -> array`
Random Forest prediction.

#### `predict_ensemble(X) -> array`
Ensemble prediction (average of LR + RF).

#### `evaluate(X_test, y_test) -> dict`
Evaluate models on test data.

**Returns:** Dictionary with:
- `linear_regression`: {mae, rmse, predictions}
- `random_forest`: {mae, rmse, predictions}

#### `get_feature_importance(feature_names=None) -> DataFrame`
Get feature importance from Random Forest.

#### `save_models(lr_path, rf_path)`
Save trained models to pickle files.

#### `load_models(lr_path, rf_path)`
Load saved models.

**Class: ModelComparator**

#### `__init__(ml_results, lstm_results)`
Initialize comparator with results.

#### `generate_comparison_report() -> dict`
Generate ML vs LSTM comparison report.

#### `_compare_metrics() -> dict`
Compare MAE/RMSE metrics.

---

### 5. lstm.lstm_model

Deep Learning LSTM models.

```python
from lstm.lstm_model import LSTMForecaster

lstm = LSTMForecaster(sequence_length=7, units=64, epochs=50, batch_size=32)
lstm.build_model((7, 1))
lstm.train(X_train, y_train, X_val, y_val)
forecast = lstm.forecast(X_input, steps=7)
```

**Class: LSTMForecaster**

#### `__init__(sequence_length=7, units=64, epochs=50, batch_size=32)`
Initialize LSTM model configuration.

#### `build_model(input_shape)`
Build LSTM neural network.

**Parameters:**
- `input_shape`: (sequence_length, features) typically (7, 1)

#### `train(X_train, y_train, X_val=None, y_val=None)`
Train the LSTM model with optional validation.

#### `evaluate(X_test, y_test) -> dict`
Evaluate on test data.

**Returns:** Dictionary with:
- `mae`: Mean Absolute Error
- `rmse`: Root Mean Squared Error
- `predictions`: Model predictions
- `actual`: Actual values

#### `forecast(X_input, steps=7) -> array`
Generate forecasts for future steps.

**Parameters:**
- `X_input`: Input sequence (7, 1)
- `steps`: Number of steps to forecast

**Returns:** Array of forecasted values

#### `forecast_multiple(last_sequence, days=7, interval=1) -> DataFrame`
Generate multiple forecasts with DataFrame output.

#### `save_model(filepath)`
Save trained model to HDF5 file.

#### `load_model(filepath)`
Load trained model from HDF5 file.

#### `get_training_history() -> dict`
Get training history with loss/metrics.

**Class: LSTMEnsemble**

#### `__init__(num_models=3, sequence_length=7)`
Initialize ensemble of multiple LSTM models.

#### `build_all(input_shape)`
Build all ensemble models.

#### `train_all(X_train, y_train, X_val=None, y_val=None)`
Train all models.

#### `ensemble_forecast(X_input, steps=7) -> dict`
Generate ensemble forecast with mean and std.

---

### 6. forecasting.forecasting_engine

Water demand forecasting.

```python
from forecasting.forecasting_engine import ForecastingEngine

engine = ForecastingEngine(ml_model, lstm_model, scaler)
report = engine.generate_forecast_report(all_zones_data)
```

**Class: ForecastingEngine**

#### `__init__(ml_model, lstm_model, scaler=None)`
Initialize forecasting engine.

#### `predict_ml(features) -> array`
Make ML-based predictions.

#### `predict_lstm(sequences, days=7) -> array`
Make LSTM-based predictions.

#### `area_wise_forecast(zone_name, features_df, lstm_sequences=None, days=7) -> dict`
Generate area-specific forecast.

**Returns:** Dictionary with:
- `zone`: Zone name
- `timestamp`: Generation time
- `ml_forecast`: ML prediction
- `lstm_forecast`: LSTM prediction
- `ensemble_forecast`: Average prediction
- `forecast_days`: Forecast horizon
- `sample_count`: Number of samples

#### `detect_peak_demand(current_demand, threshold_percent=0.85) -> dict`
Detect peak demand periods.

**Returns:** Dictionary with:
- `is_peak`: Boolean
- `current_demand`: Current value
- `peak_threshold`: Peak threshold
- `utilization_percent`: % utilization

#### `generate_forecast_report(all_zones_data, lstm_data=None) -> dict`
Generate comprehensive report for all zones.

#### `forecast_to_dataframe(report) -> DataFrame`
Convert report to DataFrame.

#### `get_forecast_summary() -> dict`
Get summary of cached forecasts.

---

### 7. decision_support.dss

Decision Support System.

```python
from decision_support.dss import DecisionSupportSystem, AlertLevel, RationingPlan

dss = DecisionSupportSystem(supply_capacity=5000)
analysis = dss.check_demand_vs_supply(3500, 4200)
alert = dss.generate_alert(analysis, zone='Central')
recommendation = dss.generate_comprehensive_recommendation(zones_demand)
```

**Enums:**

#### `AlertLevel`
- `CRITICAL`: ≥90% capacity
- `WARNING`: ≥75% capacity
- `ALERT`: ≥60% capacity
- `NORMAL`: <60% capacity

#### `RationingPlan`
- `NO_RATIONING`: 0% reduction
- `LIGHT_RATIONING`: 10% reduction
- `MODERATE_RATIONING`: 20% reduction
- `SEVERE_RATIONING`: 30% reduction

**Class: DecisionSupportSystem**

#### `__init__(supply_capacity=5000, critical_threshold=0.90, ...)`
Initialize DSS with thresholds.

#### `check_demand_vs_supply(current_demand, forecasted_demand) -> dict`
Compare demand against supply.

**Returns:** Dictionary with:
- `timestamp`: Analysis time
- `current_demand`, `current_utilization_percent`
- `forecasted_demand`, `forecasted_utilization_percent`
- `supply_capacity`
- `alert_level`: AlertLevel enum
- `demand_exceeds_supply`, `forecast_exceeds_supply`: Booleans

#### `generate_alert(demand_analysis, zone=None) -> dict`
Generate alert message.

**Returns:** Dictionary with:
- `timestamp`, `zone`
- `alert_level`: String
- `message`: Alert text
- `current_utilization`, `forecasted_utilization`
- `demand_exceeds_supply`

#### `suggest_rationing_plan(forecasted_utilization) -> dict`
Suggest rationing plan.

**Returns:** Dictionary with:
- `timestamp`
- `forecasted_utilization`
- `rationing_plan`: String
- `implementation_details`: Details dict

#### `identify_priority_zones(zones_forecast, top_n=3) -> list`
Identify top priority zones.

**Returns:** List of priority zones with demand and utilization.

#### `generate_comprehensive_recommendation(all_zones_analysis) -> dict`
Generate full recommendation.

**Returns:** Dictionary with:
- `timestamp`
- `total_demand`, `average_utilization`
- `supply_capacity`
- `priority_zones`: List
- `rationing_plan`: Dict
- `key_actions`: List of action strings
- `expected_impact`: Impact dict

#### `export_alerts_to_dataframe() -> DataFrame`
Convert alert history to DataFrame.

#### `export_recommendations_to_dataframe() -> DataFrame`
Convert recommendation history to DataFrame.

#### `get_system_status() -> dict`
Get current system status.

---

### 8. dashboard.dashboard

Streamlit web dashboard.

```bash
streamlit run dashboard/dashboard.py
```

**Pages:**
- Overview: System metrics
- Live IoT Data: Real-time sensors
- Demand Forecasting: Predictions
- ML vs LSTM Comparison: Model comparison
- Decision Support: Alerts and recommendations
- Analytics: Historical analysis

---

## Configuration (utils/config.py)

```python
# Data paths
DATASET_FILE = 'data/water_consumption.csv'
DATA_DIR = 'data'
MODELS_DIR = 'models'
LOGS_DIR = 'logs'

# Dataset
ZONES = ['North', 'South', 'East', 'West', 'Central']
TRAIN_TEST_SPLIT = 0.8
VALIDATION_SPLIT = 0.1

# LSTM
SEQUENCE_LENGTH = 7
FORECAST_DAYS_SHORT = 7
FORECAST_DAYS_LONG = 30
LSTM_EPOCHS = 50
LSTM_BATCH_SIZE = 32

# DSS
WATER_SUPPLY_CAPACITY = 5000  # L/min
CRITICAL_THRESHOLD = 0.90
WARNING_THRESHOLD = 0.75
ALERT_THRESHOLD = 0.60

# Other
IOT_UPDATE_INTERVAL = 5  # seconds
DASHBOARD_UPDATE_INTERVAL = 10  # seconds
```

---

## Usage Examples

### Complete Pipeline
```python
from main import WaterDemandApplication

app = WaterDemandApplication()
app.run_full_pipeline()
```

### Custom Training
```python
from preprocessing.data_processor import DataProcessor
from models.ml_models import MLModelsTrainer
from lstm.lstm_model import LSTMForecaster

# Preprocess
processor = DataProcessor()
data = processor.preprocess_full_pipeline('data/water_consumption.csv')

# Train ML
ml_trainer = MLModelsTrainer()
ml_trainer.train(
    data['df_ml_train'][['population', 'rainfall', 'temperature', 'season_encoded', 'hour']].values,
    data['df_ml_train']['water_usage'].values
)

# Train LSTM
lstm = LSTMForecaster(epochs=100)
lstm.build_model((7, 1))
lstm.train(data['X_lstm_train'], data['y_lstm_train'], 
          data['X_lstm_test'], data['y_lstm_test'])
```

### Generate Forecasts
```python
from forecasting.forecasting_engine import ForecastingEngine

engine = ForecastingEngine(ml_trainer, lstm, processor.scaler)

# Zone forecast
forecast = engine.area_wise_forecast('North', df)
print(f"North demand: {forecast['ensemble_forecast']} L")

# All zones report
report = engine.generate_forecast_report(df)
df_forecasts = engine.forecast_to_dataframe(report)
```

### Decision Support
```python
from decision_support.dss import DecisionSupportSystem

dss = DecisionSupportSystem(supply_capacity=5000)

# Check demand
analysis = dss.check_demand_vs_supply(3500, 4200)

# Generate alert
alert = dss.generate_alert(analysis, zone='Central')
print(f"{alert['alert_level']}: {alert['message']}")

# Get recommendation
zones_demand = {'North': 2000, 'South': 2500, ...}
rec = dss.generate_comprehensive_recommendation(zones_demand)
print(f"Plan: {rec['rationing_plan']['rationing_plan']}")
print(f"Actions: {rec['key_actions']}")
```

---

## Error Handling

All modules include proper error handling:

```python
try:
    results = trainer.evaluate(X_test, y_test)
except ValueError as e:
    print(f"Error: {e}")  # e.g., "Models not trained yet"
```

---

## Performance Tips

1. **Reduce LSTM batch size** if getting memory errors:
   - Edit `config.py`: `LSTM_BATCH_SIZE = 16`

2. **Use CPU if no GPU available**:
   - `pip install tensorflow-cpu`

3. **Limit data** for faster testing:
   - `generate_water_demand_dataset(days=30)`

4. **Disable validation** during LSTM training:
   - `lstm.train(X_train, y_train)` (no validation data)

---

**For more information, see README.md and QUICKSTART.md**
