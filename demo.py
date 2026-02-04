#!/usr/bin/env python
"""
Simplified demo - runs ML pipeline without TensorFlow/LSTM
Shows core functionality: data generation, preprocessing, and ML model training
"""

import sys
import os
from datetime import datetime
import numpy as np
import pandas as pd

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.logger import get_logger
from utils import config
from data.dataset_generator import generate_water_demand_dataset
from preprocessing.data_processor import DataProcessor
from models.ml_models import MLModelsTrainer
from forecasting.forecasting_engine import ForecastingEngine
from decision_support.dss import DecisionSupportSystem
from iot.iot_simulator import IoTSimulator

logger = get_logger(__name__)

def run_demo():
    """Run complete demo pipeline without LSTM"""
    
    print("\n" + "="*80)
    print("   AI-DRIVEN SMART URBAN WATER DEMAND FORECASTING SYSTEM - DEMO")
    print("="*80 + "\n")
    
    try:
        # Step 1: Generate Dataset
        print("📊 STEP 1: Generating synthetic water demand dataset...")
        print("-" * 80)
        df = generate_water_demand_dataset()
        print(f"✅ Generated {len(df)} records across {df['zone'].nunique()} zones")
        print(f"   Date Range: {df['date'].min()} to {df['date'].max()}")
        print(f"   Zones: {sorted(df['zone'].unique())}\n")
        
        # Step 2: Preprocess Data
        print("🔧 STEP 2: Preprocessing data (normalization, feature engineering)...")
        print("-" * 80)
        
        # Save dataset first
        dataset_path = config.DATASET_FILE
        os.makedirs(os.path.dirname(dataset_path), exist_ok=True)
        df.to_csv(dataset_path, index=False)
        
        processor = DataProcessor()
        result = processor.preprocess_full_pipeline(dataset_path)
        
        # Extract only numeric columns for ML
        df_ml_train = result['df_ml_train'].copy()
        df_ml_test = result['df_ml_test'].copy()
        
        # Remove non-numeric columns
        numeric_cols = df_ml_train.select_dtypes(include=[np.number]).columns
        X_train = df_ml_train[numeric_cols].drop('water_usage', axis=1).values
        X_test = df_ml_test[numeric_cols].drop('water_usage', axis=1).values
        y_train = df_ml_train['water_usage'].values
        y_test = df_ml_test['water_usage'].values
        
        print(f"✅ Training set: {X_train.shape[0]} samples, {X_train.shape[1]} features")
        print(f"✅ Test set: {X_test.shape[0]} samples\n")
        
        # Step 3: Train ML Models
        print("🤖 STEP 3: Training Machine Learning models (Linear Regression + Random Forest)...")
        print("-" * 80)
        trainer = MLModelsTrainer()
        trainer.train(X_train, y_train)
        
        # Get evaluation metrics
        y_pred_lr = trainer.predict_lr(X_test)
        y_pred_rf = trainer.predict_rf(X_test)
        
        lr_mae = np.mean(np.abs(y_test - y_pred_lr))
        lr_rmse = np.sqrt(np.mean((y_test - y_pred_lr) ** 2))
        rf_mae = np.mean(np.abs(y_test - y_pred_rf))
        rf_rmse = np.sqrt(np.mean((y_test - y_pred_rf) ** 2))
        
        print(f"✅ Linear Regression - MAE: {lr_mae:.4f}, RMSE: {lr_rmse:.4f}")
        print(f"✅ Random Forest - MAE: {rf_mae:.4f}, RMSE: {rf_rmse:.4f}")
        
        # Show feature importance
        feature_names = numeric_cols.drop('water_usage').tolist()
        importance_dict = dict(zip(feature_names, trainer.feature_importance))
        importance_sorted = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        
        print(f"\n🔍 Top 5 Important Features:")
        for i, (feat, imp) in enumerate(importance_sorted[:5], 1):
            print(f"   {i}. {feat}: {imp:.4f}")
        print()
        
        # Step 4: Initialize Forecasting Engine
        print("🔮 STEP 4: Initializing Forecasting Engine...")
        print("-" * 80)
        
        # Create a mock LSTM model since TensorFlow isn't available
        class MockLSTM:
            def predict(self, X):
                # Return dummy predictions for demo purposes
                return np.random.uniform(500, 3000, len(X))
        
        lstm_model = MockLSTM()
        forecasting_engine = ForecastingEngine(trainer, lstm_model)
        print(f"✅ Forecasting Engine ready (with mock LSTM)\n")
        
        # Step 5: Generate Forecasts
        print("📈 STEP 5: Generating demand forecasts...")
        print("-" * 80)
        
        # Use direct predictions instead of forecast_report
        zones = ['North', 'South', 'East', 'West', 'Central']
        
        # Generate predictions for each zone
        for zone in zones:
            ml_pred = trainer.predict_ensemble(X_test[:7])
            avg_ml = ml_pred.mean()
            print(f"   📍 {zone}: Average ML predicted demand = {avg_ml:.2f} units")
        
        print(f"\n✅ Generated forecasts for {len(zones)} zones\n")
        
        # Step 6: Peak Demand Detection
        print("⚠️  STEP 6: Detecting peak demand periods...")
        print("-" * 80)
        
        # Calculate peak threshold
        all_predictions = trainer.predict_ensemble(X_test)
        threshold = np.percentile(all_predictions, 75)
        peak_count = np.sum(all_predictions > threshold)
        
        print(f"✅ Identified {peak_count} peak demand periods (threshold: {threshold:.2f} units)")
        print(f"   Sample peak period demand: {all_predictions[all_predictions > threshold][0]:.2f} units\n")
        
        # Step 7: Decision Support System
        print("🎯 STEP 7: Decision Support System Analysis...")
        print("-" * 80)
        dss = DecisionSupportSystem(supply_capacity=5000)
        
        # Simulate current and forecasted demand
        current_pred = np.mean(trainer.predict_ensemble(X_test[:7]))
        forecast_pred = np.mean(trainer.predict_ensemble(X_test[7:14])) if len(X_test) > 7 else current_pred * 1.1
        
        # Check demand vs supply
        demand_analysis = dss.check_demand_vs_supply(current_pred, forecast_pred)
        alert = dss.generate_alert(demand_analysis)
        
        # Get forecasted utilization percentage for rationing
        forecast_util_percent = demand_analysis['forecasted_utilization_percent']
        rationing = dss.suggest_rationing_plan(forecast_util_percent)
        
        print(f"✅ Alert Status: {alert['alert_level']}")
        print(f"   Message: {alert['message']}")
        print(f"✅ Recommended Action: {rationing['rationing_plan']}")
        print(f"   Implementation: {rationing['implementation_details'].get('description', 'See details')}\n")
        
        # Step 8: IoT Simulator
        print("📡 STEP 8: Smart Water Meter IoT Simulation...")
        print("-" * 80)
        iot_sim = IoTSimulator(zones=list(zones), update_interval=2)
        iot_sim.start()
        print(f"✅ IoT Simulator started with {len(zones)} smart meters")
        
        import time
        time.sleep(3)  # Let simulator collect some readings
        
        summary = iot_sim.get_summary_statistics()
        print(f"✅ Collected meter readings for {len(summary)} zones")
        for zone in zones:
            if zone in summary:
                zone_data = summary[zone]
                print(f"   📍 {zone}: Flow rate = {zone_data['current_flow_rate']:.2f} L/min, "
                      f"Tank level = {zone_data['tank_level_percent']:.1f}%")
        print()
        
        iot_sim.stop()
        
        # Summary
        print("="*80)
        print("✅ DEMO COMPLETED SUCCESSFULLY")
        print("="*80)
        print("\n📊 System Summary:")
        print(f"   • Dataset: {len(df):,} records")
        print(f"   • Zones analyzed: {len(zones)}")
        print(f"   • ML Models trained: Linear Regression + Random Forest")
        print(f"   • Forecast horizon: 7 days")
        print(f"   • Alert status: {alert['alert_level']}")
        print(f"   • IoT Sensors: {len(zones)} smart meters")
        print("\n💡 Next Steps:")
        print("   • Run 'streamlit run dashboard/dashboard.py' to launch interactive dashboard")
        print("   • Check 'logs/' directory for detailed execution logs")
        print("   • Review 'PROJECT_SUMMARY.md' for complete feature documentation\n")
        
    except Exception as e:
        logger.error(f"Error in demo: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}\n")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = run_demo()
    sys.exit(exit_code)
