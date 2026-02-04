"""
Deep Learning LSTM Model for time-series forecasting
"""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
import os

try:
    from tensorflow import keras  # type: ignore
    from tensorflow.keras import layers, Sequential, callbacks  # type: ignore
    from tensorflow.keras.optimizers import Adam  # type: ignore
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False

class LSTMForecaster:
    """LSTM model for water demand time-series forecasting"""
    
    def __init__(self, sequence_length=7, units=64, epochs=50, batch_size=32):
        """
        Initialize LSTM model
        
        Args:
            sequence_length: Number of time steps in input sequences
            units: Number of LSTM units
            epochs: Training epochs
            batch_size: Training batch size
        """
        self.sequence_length = sequence_length
        self.units = units
        self.epochs = epochs
        self.batch_size = batch_size
        self.model = None
        self.history = None
        self.scaler = None
        
    def build_model(self, input_shape):
        """
        Build LSTM neural network
        
        Args:
            input_shape: Shape of input data (sequence_length, features)
        """
        self.model = Sequential([
            layers.LSTM(self.units, activation='relu', return_sequences=True, 
                       input_shape=input_shape),
            layers.Dropout(0.2),
            layers.LSTM(self.units // 2, activation='relu', return_sequences=False),
            layers.Dropout(0.2),
            layers.Dense(32, activation='relu'),
            layers.Dense(16, activation='relu'),
            layers.Dense(1)
        ])
        
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        print("LSTM model built successfully")
        self.model.summary()
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """
        Train LSTM model
        
        Args:
            X_train: Training sequences
            y_train: Training targets
            X_val: Validation sequences
            y_val: Validation targets
        """
        if self.model is None:
            raise ValueError("Model not built yet. Call build_model() first.")
        
        # Prepare callbacks
        early_stopping = callbacks.EarlyStopping(
            monitor='val_loss' if X_val is not None else 'loss',
            patience=10,
            restore_best_weights=True
        )
        
        reduce_lr = callbacks.ReduceLROnPlateau(
            monitor='val_loss' if X_val is not None else 'loss',
            factor=0.5,
            patience=5,
            min_lr=0.00001
        )
        
        validation_data = (X_val, y_val) if X_val is not None else None
        
        print("Starting LSTM training...")
        self.history = self.model.fit(
            X_train, y_train,
            epochs=self.epochs,
            batch_size=self.batch_size,
            validation_data=validation_data,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        print("LSTM training complete!")
    
    def evaluate(self, X_test, y_test):
        """
        Evaluate model on test data
        
        Args:
            X_test: Test sequences
            y_test: Test targets
            
        Returns:
            Dictionary with evaluation metrics
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        y_pred = self.model.predict(X_test, verbose=0)
        
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        print("\n" + "="*50)
        print("LSTM MODEL EVALUATION")
        print("="*50)
        print(f"MAE:  {mae:.4f}")
        print(f"RMSE: {rmse:.4f}")
        print("="*50 + "\n")
        
        return {
            'mae': mae,
            'rmse': rmse,
            'predictions': y_pred.flatten(),
            'actual': y_test.flatten()
        }
    
    def forecast(self, X_input, steps=7):
        """
        Make forecasts for future time steps
        
        Args:
            X_input: Input sequence for forecasting
            steps: Number of steps to forecast
            
        Returns:
            Array of forecasted values
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        forecasts = []
        current_sequence = X_input.copy()
        
        for _ in range(steps):
            # Predict next value
            next_pred = self.model.predict(
                current_sequence.reshape(1, self.sequence_length, 1),
                verbose=0
            )
            forecasts.append(next_pred[0, 0])
            
            # Update sequence for next prediction
            current_sequence = np.append(current_sequence[1:], next_pred)
        
        return np.array(forecasts)
    
    def forecast_multiple(self, last_sequence, days=7, interval=1):
        """
        Generate multiple forecasts
        
        Args:
            last_sequence: Last sequence from data
            days: Number of days to forecast
            interval: Update interval (hours)
            
        Returns:
            DataFrame with forecasts
        """
        forecasts = self.forecast(last_sequence, steps=days)
        
        forecast_df = pd.DataFrame({
            'day': range(1, days + 1),
            'forecasted_demand': forecasts
        })
        
        return forecast_df
    
    def save_model(self, filepath):
        """
        Save trained model
        
        Args:
            filepath: Path to save model
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.model.save(filepath)
        print(f"LSTM model saved to {filepath}")
    
    def load_model(self, filepath):
        """
        Load trained model
        
        Args:
            filepath: Path to model
        """
        self.model = keras.models.load_model(filepath)
        print(f"LSTM model loaded from {filepath}")
    
    def get_training_history(self):
        """Get training history"""
        if self.history is None:
            return None
        
        return {
            'loss': self.history.history.get('loss', []),
            'val_loss': self.history.history.get('val_loss', []),
            'mae': self.history.history.get('mae', []),
            'val_mae': self.history.history.get('val_mae', [])
        }


class LSTMEnsemble:
    """Ensemble of LSTM models for robust forecasting"""
    
    def __init__(self, num_models=3, sequence_length=7):
        self.models = [LSTMForecaster(sequence_length=sequence_length) 
                      for _ in range(num_models)]
        self.num_models = num_models
    
    def build_all(self, input_shape):
        """Build all ensemble models"""
        for i, model in enumerate(self.models):
            model.build_model(input_shape)
            print(f"Model {i+1}/{self.num_models} built")
    
    def train_all(self, X_train, y_train, X_val=None, y_val=None):
        """Train all ensemble models"""
        for i, model in enumerate(self.models):
            print(f"\n{'='*50}")
            print(f"Training ensemble model {i+1}/{self.num_models}")
            print('='*50)
            model.train(X_train, y_train, X_val, y_val)
    
    def ensemble_forecast(self, X_input, steps=7):
        """
        Generate ensemble forecast (average of all models)
        
        Args:
            X_input: Input sequence
            steps: Forecast steps
            
        Returns:
            Mean and std of ensemble predictions
        """
        all_forecasts = []
        
        for model in self.models:
            forecast = model.forecast(X_input, steps=steps)
            all_forecasts.append(forecast)
        
        all_forecasts = np.array(all_forecasts)
        mean_forecast = np.mean(all_forecasts, axis=0)
        std_forecast = np.std(all_forecasts, axis=0)
        
        return {
            'mean': mean_forecast,
            'std': std_forecast,
            'all_forecasts': all_forecasts
        }
