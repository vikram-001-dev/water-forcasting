"""
Main Application Flow - Orchestrate end-to-end execution
"""
import sys
import os
import time
import threading
from datetime import datetime

# Add paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.dataset_generator import generate_water_demand_dataset, save_dataset
from preprocessing.data_processor import DataProcessor
from models.ml_models import MLModelsTrainer, ModelComparator
from lstm.lstm_model import LSTMForecaster
from forecasting.forecasting_engine import ForecastingEngine
from decision_support.dss import DecisionSupportSystem
from iot.iot_simulator import IoTSimulator
from utils.logger import get_logger
from utils.config import (
    DATASET_FILE, ZONES, ML_MODELS_FILE, LSTM_MODEL_FILE,
    SCALER_FILE, SEQUENCE_LENGTH, LSTM_EPOCHS, LSTM_BATCH_SIZE
)

logger = get_logger(__name__)

class WaterDemandApplication:
    """Main application orchestrator"""
    
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self.data_processor = None
        self.ml_trainer = None
        self.lstm_model = None
        self.forecasting_engine = None
        self.dss = None
        self.iot_simulator = None
        
    def step_1_generate_dataset(self):
        """Step 1: Generate realistic water demand dataset"""
        self.logger.info("="*60)
        self.logger.info("STEP 1: Generating Water Demand Dataset")
        self.logger.info("="*60)
        
        try:
            if os.path.exists(DATASET_FILE):
                self.logger.info(f"Dataset already exists at {DATASET_FILE}")
            else:
                self.logger.info("Generating new dataset...")
                df = generate_water_demand_dataset(days=365, zones=ZONES)
                save_dataset(df, DATASET_FILE)
                self.logger.info("✓ Dataset generation complete")
        except Exception as e:
            self.logger.error(f"Error in dataset generation: {e}")
            raise
    
    def step_2_preprocess_data(self):
        """Step 2: Preprocess and prepare data"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 2: Data Preprocessing")
        self.logger.info("="*60)
        
        try:
            self.data_processor = DataProcessor()
            self.data_processor.preprocess_full_pipeline(
                DATASET_FILE,
                test_size=0.2,
                sequence_length=SEQUENCE_LENGTH
            )
            self.logger.info("✓ Data preprocessing complete")
        except Exception as e:
            self.logger.error(f"Error in preprocessing: {e}")
            raise
    
    def step_3_train_ml_models(self):
        """Step 3: Train ML models (Linear Regression & Random Forest)"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 3: Training ML Models")
        self.logger.info("="*60)
        
        try:
            self.ml_trainer = MLModelsTrainer()
            
            # Prepare data
            train_df = self.data_processor.processed_data['df_ml_train']
            test_df = self.data_processor.processed_data['df_ml_test']
            
            X_train = train_df[['population', 'rainfall', 'temperature', 'season_encoded', 'hour']]
            y_train = train_df['water_usage']
            
            X_test = test_df[['population', 'rainfall', 'temperature', 'season_encoded', 'hour']]
            y_test = test_df['water_usage']
            
            # Train
            self.ml_trainer.train(X_train.values, y_train.values)
            
            # Evaluate
            ml_results = self.ml_trainer.evaluate(X_test.values, y_test.values)
            
            # Display feature importance
            feature_names = ['population', 'rainfall', 'temperature', 'season_encoded', 'hour']
            importance_df = self.ml_trainer.get_feature_importance(feature_names)
            self.logger.info("\nFeature Importance:")
            self.logger.info(importance_df.to_string())
            
            self.logger.info("✓ ML models training complete")
            
            return ml_results
        except Exception as e:
            self.logger.error(f"Error in ML training: {e}")
            raise
    
    def step_4_train_lstm_model(self):
        """Step 4: Train LSTM deep learning model"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 4: Training LSTM Model")
        self.logger.info("="*60)
        
        try:
            # Get prepared data
            X_train = self.data_processor.processed_data['X_lstm_train']
            X_test = self.data_processor.processed_data['X_lstm_test']
            y_train = self.data_processor.processed_data['y_lstm_train']
            y_test = self.data_processor.processed_data['y_lstm_test']
            
            # Split validation set
            split_idx = int(len(X_train) * 0.8)
            X_tr = X_train[:split_idx]
            X_val = X_train[split_idx:]
            y_tr = y_train[:split_idx]
            y_val = y_train[split_idx:]
            
            # Build and train
            self.lstm_model = LSTMForecaster(
                sequence_length=SEQUENCE_LENGTH,
                units=64,
                epochs=LSTM_EPOCHS,
                batch_size=LSTM_BATCH_SIZE
            )
            
            self.lstm_model.build_model((SEQUENCE_LENGTH, 1))
            self.lstm_model.train(X_tr, y_tr, X_val, y_val)
            
            # Evaluate
            lstm_results = self.lstm_model.evaluate(X_test, y_test)
            
            self.logger.info("✓ LSTM training complete")
            
            return lstm_results
        except Exception as e:
            self.logger.error(f"Error in LSTM training: {e}")
            raise
    
    def step_5_initialize_forecasting_engine(self):
        """Step 5: Initialize forecasting engine"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 5: Initializing Forecasting Engine")
        self.logger.info("="*60)
        
        try:
            self.forecasting_engine = ForecastingEngine(
                ml_model=self.ml_trainer,
                lstm_model=self.lstm_model,
                scaler=self.data_processor.scaler
            )
            self.logger.info("✓ Forecasting engine initialized")
        except Exception as e:
            self.logger.error(f"Error in forecasting engine init: {e}")
            raise
    
    def step_6_initialize_decision_support(self):
        """Step 6: Initialize Decision Support System"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 6: Initializing Decision Support System")
        self.logger.info("="*60)
        
        try:
            self.dss = DecisionSupportSystem(
                supply_capacity=5000,
                critical_threshold=0.90,
                warning_threshold=0.75,
                alert_threshold=0.60
            )
            self.logger.info("✓ Decision Support System initialized")
        except Exception as e:
            self.logger.error(f"Error in DSS init: {e}")
            raise
    
    def step_7_initialize_iot_simulator(self):
        """Step 7: Initialize IoT Simulator"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 7: Initializing IoT Simulator")
        self.logger.info("="*60)
        
        try:
            self.iot_simulator = IoTSimulator(zones=ZONES, update_interval=5)
            self.logger.info("✓ IoT Simulator initialized")
        except Exception as e:
            self.logger.error(f"Error in IoT init: {e}")
            raise
    
    def step_8_run_complete_system(self):
        """Step 8: Run complete system demonstration"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 8: Running Complete System")
        self.logger.info("="*60)
        
        try:
            # Start IoT simulator
            self.iot_simulator.start()
            self.logger.info("IoT Simulator started")
            
            # Run for demonstration
            self.logger.info("\nCollecting IoT data for 30 seconds...")
            time.sleep(30)
            
            # Get latest data
            iot_data = self.iot_simulator.get_latest_data()
            
            # Generate forecasts
            self.logger.info("\nGenerating forecasts...")
            df = self.data_processor.processed_data['df_full']
            
            # Sample forecasts for each zone
            for zone in ZONES:
                forecast = self.forecasting_engine.area_wise_forecast(
                    zone,
                    df
                )
                
                if forecast:
                    self.logger.info(f"\n{zone} Zone Forecast:")
                    self.logger.info(f"  ML Forecast: {forecast['ml_forecast']:.2f}")
                    self.logger.info(f"  LSTM Forecast: {forecast['lstm_forecast']:.2f}")
                    self.logger.info(f"  Ensemble Forecast: {forecast['ensemble_forecast']:.2f}")
            
            # Generate alerts and recommendations
            self.logger.info("\n" + "-"*60)
            self.logger.info("Generating System Alerts and Recommendations")
            self.logger.info("-"*60)
            
            zones_demand = {zone: np.random.uniform(2000, 4500) for zone in ZONES}
            
            for zone, demand in zones_demand.items():
                forecasted = np.random.uniform(demand * 0.95, demand * 1.1)
                
                analysis = self.dss.check_demand_vs_supply(demand, forecasted)
                alert = self.dss.generate_alert(analysis, zone)
                
                self.logger.info(f"\n{zone}: {alert['message']}")
                self.logger.info(f"  Utilization: {alert['current_utilization']:.1f}%")
            
            # Overall recommendation
            recommendation = self.dss.generate_comprehensive_recommendation(zones_demand)
            
            self.logger.info(f"\n{'='*60}")
            self.logger.info("Overall System Recommendation:")
            self.logger.info(f"{'='*60}")
            self.logger.info(f"Rationing Plan: {recommendation['rationing_plan']['rationing_plan']}")
            self.logger.info("\nKey Actions:")
            for action in recommendation['key_actions']:
                self.logger.info(f"  • {action}")
            
            # Stop IoT simulator
            self.iot_simulator.stop()
            self.logger.info("\n✓ System demonstration complete")
            
        except Exception as e:
            self.logger.error(f"Error in system run: {e}")
            self.iot_simulator.stop()
            raise
    
    def step_9_save_models(self):
        """Step 9: Save trained models"""
        self.logger.info("\n" + "="*60)
        self.logger.info("STEP 9: Saving Models")
        self.logger.info("="*60)
        
        try:
            os.makedirs(os.path.dirname(os.path.abspath(LSTM_MODEL_FILE)), exist_ok=True)
            
            # Save ML models
            self.ml_trainer.save_models(
                f"{os.path.splitext(ML_MODELS_FILE)[0]}_lr.pkl",
                f"{os.path.splitext(ML_MODELS_FILE)[0]}_rf.pkl"
            )
            
            # Save LSTM model
            self.lstm_model.save_model(LSTM_MODEL_FILE)
            
            # Save preprocessors
            self.data_processor.save_preprocessors(
                f"{SCALER_FILE}",
                f"{os.path.splitext(SCALER_FILE)[0]}_encoder.pkl"
            )
            
            self.logger.info("✓ Models saved successfully")
        except Exception as e:
            self.logger.error(f"Error saving models: {e}")
            raise
    
    def run_full_pipeline(self):
        """Execute complete pipeline"""
        self.logger.info("\n" + "█"*60)
        self.logger.info("█ AI-DRIVEN SMART URBAN WATER DEMAND FORECASTING SYSTEM █")
        self.logger.info("█"*60)
        
        try:
            # Execute all steps
            self.step_1_generate_dataset()
            self.step_2_preprocess_data()
            ml_results = self.step_3_train_ml_models()
            lstm_results = self.step_4_train_lstm_model()
            self.step_5_initialize_forecasting_engine()
            self.step_6_initialize_decision_support()
            self.step_7_initialize_iot_simulator()
            self.step_8_run_complete_system()
            self.step_9_save_models()
            
            # Final summary
            self.logger.info("\n" + "█"*60)
            self.logger.info("█" + " "*58 + "█")
            self.logger.info("█" + " SYSTEM SUCCESSFULLY INITIALIZED AND TESTED ".center(58) + "█")
            self.logger.info("█" + " "*58 + "█")
            self.logger.info("█"*60)
            
            self.logger.info("\nTo launch the dashboard, run:")
            self.logger.info("  streamlit run dashboard/dashboard.py")
            
        except Exception as e:
            self.logger.error(f"\n✗ Pipeline failed: {e}")
            raise

if __name__ == "__main__":
    import numpy as np
    
    app = WaterDemandApplication()
    app.run_full_pipeline()
