"""
Machine Learning Models: Linear Regression and Random Forest
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from datetime import datetime

class MLModelsTrainer:
    """Train and evaluate ML models for water demand forecasting"""
    
    def __init__(self):
        self.lr_model = LinearRegression()
        self.rf_model = RandomForestRegressor(
            n_estimators=100,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.models_trained = False
        self.feature_importance = None
        
    def train(self, X_train, y_train):
        """
        Train both models
        
        Args:
            X_train: Training features
            y_train: Training target
        """
        print("Training Linear Regression model...")
        self.lr_model.fit(X_train, y_train)
        print("✓ Linear Regression trained")
        
        print("Training Random Forest model...")
        self.rf_model.fit(X_train, y_train)
        print("✓ Random Forest trained")
        
        # Store feature importance
        self.feature_importance = self.rf_model.feature_importances_
        self.models_trained = True
        
        print("Models training complete!")
    
    def predict_lr(self, X):
        """Linear Regression prediction"""
        if not self.models_trained:
            raise ValueError("Models not trained yet")
        return self.lr_model.predict(X)
    
    def predict_rf(self, X):
        """Random Forest prediction"""
        if not self.models_trained:
            raise ValueError("Models not trained yet")
        return self.rf_model.predict(X)
    
    def evaluate(self, X_test, y_test):
        """
        Evaluate models on test data
        
        Args:
            X_test: Test features
            y_test: Test target
            
        Returns:
            Dictionary with evaluation metrics
        """
        if not self.models_trained:
            raise ValueError("Models not trained yet")
        
        # Linear Regression predictions
        y_pred_lr = self.lr_model.predict(X_test)
        mae_lr = mean_absolute_error(y_test, y_pred_lr)
        rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
        
        # Random Forest predictions
        y_pred_rf = self.rf_model.predict(X_test)
        mae_rf = mean_absolute_error(y_test, y_pred_rf)
        rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
        
        results = {
            'linear_regression': {
                'mae': mae_lr,
                'rmse': rmse_lr,
                'predictions': y_pred_lr
            },
            'random_forest': {
                'mae': mae_rf,
                'rmse': rmse_rf,
                'predictions': y_pred_rf
            }
        }
        
        print("\n" + "="*50)
        print("MODEL EVALUATION RESULTS")
        print("="*50)
        print("\nLinear Regression:")
        print(f"  MAE:  {mae_lr:.4f}")
        print(f"  RMSE: {rmse_lr:.4f}")
        
        print("\nRandom Forest:")
        print(f"  MAE:  {mae_rf:.4f}")
        print(f"  RMSE: {rmse_rf:.4f}")
        print("="*50 + "\n")
        
        return results
    
    def get_feature_importance(self, feature_names=None):
        """
        Get feature importance from Random Forest
        
        Args:
            feature_names: Names of features
            
        Returns:
            DataFrame with feature importance
        """
        if self.feature_importance is None:
            raise ValueError("Model not trained yet")
        
        if feature_names is None:
            feature_names = [f"Feature_{i}" for i in range(len(self.feature_importance))]
        
        importance_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': self.feature_importance
        }).sort_values('Importance', ascending=False)
        
        return importance_df
    
    def save_models(self, lr_path, rf_path):
        """
        Save trained models
        
        Args:
            lr_path: Path to save Linear Regression model
            rf_path: Path to save Random Forest model
        """
        if not self.models_trained:
            raise ValueError("Models not trained yet")
        
        joblib.dump(self.lr_model, lr_path)
        joblib.dump(self.rf_model, rf_path)
        print(f"Linear Regression saved to {lr_path}")
        print(f"Random Forest saved to {rf_path}")
    
    def load_models(self, lr_path, rf_path):
        """
        Load trained models
        
        Args:
            lr_path: Path to Linear Regression model
            rf_path: Path to Random Forest model
        """
        self.lr_model = joblib.load(lr_path)
        self.rf_model = joblib.load(rf_path)
        self.feature_importance = self.rf_model.feature_importances_
        self.models_trained = True
        print(f"Loaded Linear Regression from {lr_path}")
        print(f"Loaded Random Forest from {rf_path}")
    
    def predict_ensemble(self, X):
        """
        Ensemble prediction (average of both models)
        
        Args:
            X: Input features
            
        Returns:
            Ensemble predictions
        """
        lr_pred = self.predict_lr(X)
        rf_pred = self.predict_rf(X)
        ensemble_pred = (lr_pred + rf_pred) / 2
        return ensemble_pred


class ModelComparator:
    """Compare ML models with LSTM model"""
    
    def __init__(self, ml_results, lstm_results):
        """
        Initialize comparator
        
        Args:
            ml_results: Results from ML models
            lstm_results: Results from LSTM model
        """
        self.ml_results = ml_results
        self.lstm_results = lstm_results
    
    def generate_comparison_report(self):
        """Generate comparison report"""
        report = {
            'timestamp': datetime.now(),
            'ml_models': self.ml_results,
            'lstm_model': self.lstm_results,
            'comparison': self._compare_metrics()
        }
        return report
    
    def _compare_metrics(self):
        """Compare metrics between models"""
        lr_mae = self.ml_results['linear_regression']['mae']
        rf_mae = self.ml_results['random_forest']['mae']
        lstm_mae = self.lstm_results.get('mae', 0)
        
        lr_rmse = self.ml_results['linear_regression']['rmse']
        rf_rmse = self.ml_results['random_forest']['rmse']
        lstm_rmse = self.lstm_results.get('rmse', 0)
        
        return {
            'best_mae_model': min(
                [('Linear Regression', lr_mae), ('Random Forest', rf_mae), ('LSTM', lstm_mae)],
                key=lambda x: x[1]
            ),
            'best_rmse_model': min(
                [('Linear Regression', lr_rmse), ('Random Forest', rf_rmse), ('LSTM', lstm_rmse)],
                key=lambda x: x[1]
            )
        }
