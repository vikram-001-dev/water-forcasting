"""
Data preprocessing module for Water Demand Forecasting System
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from datetime import datetime
import joblib

class DataProcessor:
    """Handle data preprocessing, normalization, and time-series formatting"""
    
    def __init__(self):
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.season_encoder = LabelEncoder()
        self.processed_data = None
        
    def load_data(self, filepath):
        """Load raw data from CSV"""
        df = pd.read_csv(filepath)
        df['date'] = pd.to_datetime(df['date'])
        print(f"Loaded data shape: {df.shape}")
        return df
    
    def handle_missing_values(self, df):
        """Handle missing values in dataset"""
        # Check for missing values
        missing_count = df.isnull().sum()
        if missing_count.sum() > 0:
            print("Missing values found:")
            print(missing_count[missing_count > 0])
            
            # Fill numeric columns with mean
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            for col in numeric_columns:
                df[col].fillna(df[col].mean(), inplace=True)
            
            # Fill categorical columns with mode
            categorical_columns = df.select_dtypes(include=['object']).columns
            for col in categorical_columns:
                df[col].fillna(df[col].mode()[0], inplace=True)
            
            print("Missing values handled.")
        
        return df
    
    def encode_categorical_features(self, df, fit=True):
        """Encode categorical features"""
        df = df.copy()
        
        if fit:
            df['season_encoded'] = self.season_encoder.fit_transform(df['season'])
        else:
            df['season_encoded'] = self.season_encoder.transform(df['season'])
        
        return df
    
    def normalize_features(self, df, features, fit=True):
        """Normalize numeric features"""
        df = df.copy()
        
        if fit:
            df[features] = self.scaler.fit_transform(df[features])
        else:
            df[features] = self.scaler.transform(df[features])
        
        return df
    
    def create_time_series_data(self, df, sequence_length=7, target_column='water_usage'):
        """
        Create time-series sequences for LSTM training
        
        Args:
            df: DataFrame with sorted time-series data
            sequence_length: Number of time steps in each sequence
            target_column: Target column name
            
        Returns:
            X, y arrays for model training
        """
        data = df[target_column].values.reshape(-1, 1)
        
        # Normalize if not already done
        if data.max() > 1:
            data = self.scaler.fit_transform(data)
        
        X, y = [], []
        for i in range(len(data) - sequence_length):
            X.append(data[i:i + sequence_length])
            y.append(data[i + sequence_length])
        
        X = np.array(X)
        y = np.array(y)
        
        return X, y
    
    def preprocess_full_pipeline(self, filepath, test_size=0.2, sequence_length=7):
        """
        Execute full preprocessing pipeline
        
        Args:
            filepath: Path to raw dataset
            test_size: Fraction of data for testing
            sequence_length: Sequence length for LSTM
            
        Returns:
            Dictionary with processed data
        """
        print("Starting preprocessing pipeline...")
        
        # Load data
        df = self.load_data(filepath)
        
        # Handle missing values
        df = self.handle_missing_values(df)
        
        # Encode categorical features
        df = self.encode_categorical_features(df, fit=True)
        
        # Sort by date for time-series
        df = df.sort_values('date').reset_index(drop=True)
        
        # For ML models: normalize and prepare train-test split
        numeric_features = ['population', 'rainfall', 'temperature']
        df_ml = self.normalize_features(df, numeric_features, fit=True)
        
        split_idx = int(len(df_ml) * (1 - test_size))
        train_df = df_ml.iloc[:split_idx]
        test_df = df_ml.iloc[split_idx:]
        
        # For LSTM: create time-series sequences
        X_lstm, y_lstm = self.create_time_series_data(
            df.sort_values('date'),
            sequence_length=sequence_length,
            target_column='water_usage'
        )
        
        # Split LSTM data
        split_idx_lstm = int(len(X_lstm) * (1 - test_size))
        X_train_lstm = X_lstm[:split_idx_lstm]
        X_test_lstm = X_lstm[split_idx_lstm:]
        y_train_lstm = y_lstm[:split_idx_lstm]
        y_test_lstm = y_lstm[split_idx_lstm:]
        
        # Normalize LSTM sequences
        X_train_lstm = self.scaler.fit_transform(X_train_lstm.reshape(-1, 1)).reshape(X_train_lstm.shape)
        X_test_lstm = self.scaler.transform(X_test_lstm.reshape(-1, 1)).reshape(X_test_lstm.shape)
        
        self.processed_data = {
            'df_full': df,
            'df_ml_train': train_df,
            'df_ml_test': test_df,
            'X_lstm_train': X_train_lstm,
            'X_lstm_test': X_test_lstm,
            'y_lstm_train': y_train_lstm,
            'y_lstm_test': y_test_lstm,
            'scaler': self.scaler,
            'season_encoder': self.season_encoder
        }
        
        print("Preprocessing complete!")
        print(f"Train samples: {len(train_df)}")
        print(f"Test samples: {len(test_df)}")
        print(f"LSTM train sequences: {len(X_train_lstm)}")
        print(f"LSTM test sequences: {len(X_test_lstm)}")
        
        return self.processed_data
    
    def save_preprocessors(self, scaler_path, encoder_path):
        """Save scaler and encoder for inference"""
        joblib.dump(self.scaler, scaler_path)
        joblib.dump(self.season_encoder, encoder_path)
        print(f"Saved scaler to {scaler_path}")
        print(f"Saved encoder to {encoder_path}")
    
    def load_preprocessors(self, scaler_path, encoder_path):
        """Load saved scaler and encoder"""
        self.scaler = joblib.load(scaler_path)
        self.season_encoder = joblib.load(encoder_path)
        print(f"Loaded scaler from {scaler_path}")
        print(f"Loaded encoder from {encoder_path}")
