"""
Water Demand Forecasting Engine
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class ForecastingEngine:
    """Generate area-wise predictions and detect peak demands"""
    
    def __init__(self, ml_model, lstm_model, scaler=None):
        """
        Initialize forecasting engine
        
        Args:
            ml_model: Trained ML model (ensemble of LR and RF)
            lstm_model: Trained LSTM model
            scaler: Feature scaler for preprocessing
        """
        self.ml_model = ml_model
        self.lstm_model = lstm_model
        self.scaler = scaler
        self.forecast_cache = {}
        
    def predict_ml(self, features):
        """
        Make ML-based predictions
        
        Args:
            features: Feature matrix for prediction
            
        Returns:
            Predicted water demand
        """
        return self.ml_model.predict_ensemble(features)
    
    def predict_lstm(self, sequences, days=7):
        """
        Make LSTM-based predictions
        
        Args:
            sequences: Time-series sequences
            days: Days to forecast
            
        Returns:
            Forecasted demands
        """
        forecasts = []
        for seq in sequences:
            forecast = self.lstm_model.forecast(seq, steps=days)
            forecasts.append(forecast)
        
        return np.array(forecasts)
    
    def area_wise_forecast(self, zone_name, features_df, lstm_sequences=None, days=7):
        """
        Generate area-specific forecasts
        
        Args:
            zone_name: Zone/area name
            features_df: DataFrame with features
            lstm_sequences: Time-series sequences for LSTM
            days: Days to forecast
            
        Returns:
            Dictionary with forecasts and metrics
        """
        # Filter data for zone
        zone_data = features_df[features_df['zone'] == zone_name] if 'zone' in features_df.columns else features_df
        
        if len(zone_data) == 0:
            return None
        
        # ML prediction
        X_zone = zone_data[['population', 'rainfall', 'temperature', 'season_encoded', 'hour']]
        ml_pred = self.predict_ml(X_zone.values)
        
        # LSTM prediction
        lstm_pred = None
        if lstm_sequences is not None:
            lstm_pred = self.lstm_model.forecast(lstm_sequences, steps=days)
        
        # Ensemble prediction (if both available)
        if lstm_pred is not None:
            ensemble_pred = (ml_pred.mean() + lstm_pred.mean()) / 2
        else:
            ensemble_pred = ml_pred.mean()
        
        forecast_result = {
            'zone': zone_name,
            'timestamp': datetime.now(),
            'ml_forecast': ml_pred.mean(),
            'lstm_forecast': lstm_pred.mean() if lstm_pred is not None else None,
            'ensemble_forecast': ensemble_pred,
            'forecast_days': days,
            'ml_predictions': ml_pred,
            'lstm_predictions': lstm_pred,
            'sample_count': len(zone_data)
        }
        
        # Cache result
        self.forecast_cache[zone_name] = forecast_result
        
        return forecast_result
    
    def detect_peak_demand(self, current_demand, threshold_percent=0.85):
        """
        Detect peak demand periods
        
        Args:
            current_demand: Current water demand
            threshold_percent: Threshold percentage for peak
            
        Returns:
            Boolean indicating if peak demand
        """
        # Calculate peak threshold based on historical max
        peak_threshold = self._get_peak_threshold()
        is_peak = current_demand >= (peak_threshold * threshold_percent)
        
        return {
            'is_peak': is_peak,
            'current_demand': current_demand,
            'peak_threshold': peak_threshold,
            'utilization_percent': (current_demand / peak_threshold) * 100
        }
    
    def _get_peak_threshold(self):
        """Get peak demand threshold from cached forecasts"""
        if not self.forecast_cache:
            return 5000  # Default
        
        all_forecasts = []
        for forecast in self.forecast_cache.values():
            if forecast['ensemble_forecast']:
                all_forecasts.append(forecast['ensemble_forecast'])
        
        return max(all_forecasts) if all_forecasts else 5000
    
    def generate_forecast_report(self, all_zones_data, lstm_data=None):
        """
        Generate comprehensive forecast report for all zones
        
        Args:
            all_zones_data: DataFrame with all zones data
            lstm_data: LSTM sequences for all zones
            
        Returns:
            Dictionary with forecasts for all zones
        """
        zones = all_zones_data['zone'].unique() if 'zone' in all_zones_data.columns else ['All']
        
        report = {
            'timestamp': datetime.now(),
            'zones': {},
            'total_forecast': 0,
            'peak_zones': []
        }
        
        for zone in zones:
            lstm_seq = lstm_data.get(zone) if lstm_data else None
            forecast = self.area_wise_forecast(
                zone,
                all_zones_data,
                lstm_sequences=lstm_seq,
                days=7
            )
            
            if forecast:
                report['zones'][zone] = forecast
                report['total_forecast'] += forecast['ensemble_forecast']
                
                # Identify peak zones
                peak_info = self.detect_peak_demand(forecast['ensemble_forecast'])
                if peak_info['is_peak']:
                    report['peak_zones'].append({
                        'zone': zone,
                        'demand': forecast['ensemble_forecast'],
                        'utilization': peak_info['utilization_percent']
                    })
        
        # Sort peak zones by utilization
        report['peak_zones'] = sorted(
            report['peak_zones'],
            key=lambda x: x['utilization'],
            reverse=True
        )
        
        return report
    
    def forecast_to_dataframe(self, report):
        """
        Convert forecast report to DataFrame
        
        Args:
            report: Forecast report dictionary
            
        Returns:
            DataFrame with forecast data
        """
        records = []
        for zone, forecast_data in report['zones'].items():
            records.append({
                'timestamp': report['timestamp'],
                'zone': zone,
                'ml_forecast': forecast_data['ml_forecast'],
                'lstm_forecast': forecast_data['lstm_forecast'],
                'ensemble_forecast': forecast_data['ensemble_forecast'],
                'sample_count': forecast_data['sample_count']
            })
        
        return pd.DataFrame(records) if records else pd.DataFrame()
    
    def get_forecast_summary(self):
        """Get summary of cached forecasts"""
        summary = {
            'timestamp': datetime.now(),
            'zones_forecasted': len(self.forecast_cache),
            'forecasts': []
        }
        
        for zone, forecast in self.forecast_cache.items():
            summary['forecasts'].append({
                'zone': zone,
                'demand': forecast['ensemble_forecast'],
                'updated': forecast['timestamp']
            })
        
        return summary
