"""
Anomaly detection models for medical claims fraud detection
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple, Optional
import logging
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import xgboost as xgb
import lightgbm as lgb
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, Dropout
from tensorflow.keras.optimizers import Adam
import joblib
import os
from datetime import datetime

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Base class for anomaly detection models"""
    
    def __init__(self, model_name: str, model_version: str = "1.0"):
        self.model_name = model_name
        self.model_version = model_version
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.feature_importance = None
        
    def preprocess_data(self, data: pd.DataFrame, target_column: str = None) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """Preprocess data for model training/inference"""
        try:
            # Select numeric features
            numeric_features = data.select_dtypes(include=[np.number]).columns.tolist()
            
            # Remove target column if specified
            if target_column and target_column in numeric_features:
                numeric_features.remove(target_column)
            
            # Handle missing values
            data_clean = data[numeric_features].fillna(0)
            
            # Scale features
            X_scaled = self.scaler.fit_transform(data_clean)
            
            # Get target if specified
            y = None
            if target_column and target_column in data.columns:
                y = data[target_column].values
            
            logger.info(f"Preprocessed data: {X_scaled.shape[0]} samples, {X_scaled.shape[1]} features")
            return X_scaled, y
            
        except Exception as e:
            logger.error(f"Error preprocessing data: {e}")
            raise
    
    def save_model(self, model_path: str):
        """Save trained model"""
        try:
            os.makedirs(model_path, exist_ok=True)
            
            # Save model
            model_file = os.path.join(model_path, f"{self.model_name}_{self.model_version}.joblib")
            joblib.dump(self.model, model_file)
            
            # Save scaler
            scaler_file = os.path.join(model_path, f"{self.model_name}_scaler_{self.model_version}.joblib")
            joblib.dump(self.scaler, scaler_file)
            
            # Save metadata
            metadata = {
                'model_name': self.model_name,
                'model_version': self.model_version,
                'is_trained': self.is_trained,
                'feature_importance': self.feature_importance,
                'created_at': datetime.now().isoformat()
            }
            
            metadata_file = os.path.join(model_path, f"{self.model_name}_metadata_{self.model_version}.json")
            import json
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Model saved to {model_file}")
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise
    
    def load_model(self, model_path: str):
        """Load trained model"""
        try:
            # Load model
            model_file = os.path.join(model_path, f"{self.model_name}_{self.model_version}.joblib")
            self.model = joblib.load(model_file)
            
            # Load scaler
            scaler_file = os.path.join(model_path, f"{self.model_name}_scaler_{self.model_version}.joblib")
            self.scaler = joblib.load(scaler_file)
            
            # Load metadata
            metadata_file = os.path.join(model_path, f"{self.model_name}_metadata_{self.model_version}.json")
            import json
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            
            self.is_trained = metadata.get('is_trained', False)
            self.feature_importance = metadata.get('feature_importance')
            
            logger.info(f"Model loaded from {model_file}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise


class IsolationForestDetector(AnomalyDetector):
    """Isolation Forest for unsupervised anomaly detection"""
    
    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        super().__init__("isolation_forest", "1.0")
        self.contamination = contamination
        self.random_state = random_state
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100
        )
    
    def train(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Train the isolation forest model"""
        try:
            X, _ = self.preprocess_data(data)
            
            # Fit the model
            self.model.fit(X)
            self.is_trained = True
            
            # Calculate anomaly scores
            anomaly_scores = self.model.decision_function(X)
            predictions = self.model.predict(X)
            
            # Calculate metrics
            n_anomalies = np.sum(predictions == -1)
            anomaly_rate = n_anomalies / len(predictions)
            
            results = {
                'model_name': self.model_name,
                'n_samples': len(data),
                'n_anomalies': int(n_anomalies),
                'anomaly_rate': float(anomaly_rate),
                'mean_anomaly_score': float(np.mean(anomaly_scores)),
                'std_anomaly_score': float(np.std(anomaly_scores))
            }
            
            logger.info(f"Isolation Forest training completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error training Isolation Forest: {e}")
            raise
    
    def predict(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Predict anomalies in new data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            X, _ = self.preprocess_data(data)
            
            # Get anomaly scores and predictions
            anomaly_scores = self.model.decision_function(X)
            predictions = self.model.predict(X)
            
            # Convert to binary (0 = normal, 1 = anomaly)
            binary_predictions = (predictions == -1).astype(int)
            
            results = {
                'anomaly_scores': anomaly_scores.tolist(),
                'predictions': binary_predictions.tolist(),
                'n_anomalies': int(np.sum(binary_predictions)),
                'anomaly_rate': float(np.mean(binary_predictions))
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            raise


class AutoencoderDetector(AnomalyDetector):
    """Autoencoder for unsupervised anomaly detection"""
    
    def __init__(self, encoding_dim: int = 32, learning_rate: float = 0.001):
        super().__init__("autoencoder", "1.0")
        self.encoding_dim = encoding_dim
        self.learning_rate = learning_rate
        self.threshold = None
    
    def _build_model(self, input_dim: int):
        """Build autoencoder architecture"""
        # Input layer
        input_layer = Input(shape=(input_dim,))
        
        # Encoder
        encoded = Dense(64, activation='relu')(input_layer)
        encoded = Dropout(0.2)(encoded)
        encoded = Dense(32, activation='relu')(encoded)
        encoded = Dropout(0.2)(encoded)
        encoded = Dense(self.encoding_dim, activation='relu')(encoded)
        
        # Decoder
        decoded = Dense(32, activation='relu')(encoded)
        decoded = Dropout(0.2)(decoded)
        decoded = Dense(64, activation='relu')(decoded)
        decoded = Dropout(0.2)(decoded)
        decoded = Dense(input_dim, activation='sigmoid')(decoded)
        
        # Autoencoder model
        autoencoder = Model(input_layer, decoded)
        autoencoder.compile(optimizer=Adam(learning_rate=self.learning_rate), loss='mse')
        
        return autoencoder
    
    def train(self, data: pd.DataFrame, epochs: int = 100, batch_size: int = 32) -> Dict[str, Any]:
        """Train the autoencoder model"""
        try:
            X, _ = self.preprocess_data(data)
            
            # Build model
            self.model = self._build_model(X.shape[1])
            
            # Train the model
            history = self.model.fit(
                X, X,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=0.2,
                verbose=0
            )
            
            self.is_trained = True
            
            # Calculate reconstruction errors
            reconstructed = self.model.predict(X)
            reconstruction_errors = np.mean(np.square(X - reconstructed), axis=1)
            
            # Set threshold (95th percentile of reconstruction errors)
            self.threshold = np.percentile(reconstruction_errors, 95)
            
            results = {
                'model_name': self.model_name,
                'n_samples': len(data),
                'epochs': epochs,
                'final_loss': float(history.history['loss'][-1]),
                'final_val_loss': float(history.history['val_loss'][-1]),
                'threshold': float(self.threshold),
                'mean_reconstruction_error': float(np.mean(reconstruction_errors)),
                'std_reconstruction_error': float(np.std(reconstruction_errors))
            }
            
            logger.info(f"Autoencoder training completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error training Autoencoder: {e}")
            raise
    
    def predict(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Predict anomalies in new data"""
        if not self.is_trained or self.threshold is None:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            X, _ = self.preprocess_data(data)
            
            # Get reconstruction errors
            reconstructed = self.model.predict(X)
            reconstruction_errors = np.mean(np.square(X - reconstructed), axis=1)
            
            # Predict anomalies based on threshold
            predictions = (reconstruction_errors > self.threshold).astype(int)
            
            results = {
                'reconstruction_errors': reconstruction_errors.tolist(),
                'predictions': predictions.tolist(),
                'n_anomalies': int(np.sum(predictions)),
                'anomaly_rate': float(np.mean(predictions)),
                'threshold': float(self.threshold)
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            raise


class XGBoostDetector(AnomalyDetector):
    """XGBoost for supervised fraud detection"""
    
    def __init__(self, target_column: str = 'is_fraud'):
        super().__init__("xgboost", "1.0")
        self.target_column = target_column
        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
    
    def train(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Train the XGBoost model"""
        try:
            if self.target_column not in data.columns:
                raise ValueError(f"Target column '{self.target_column}' not found in data")
            
            X, y = self.preprocess_data(data, self.target_column)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Train model
            self.model.fit(X_train, y_train)
            self.is_trained = True
            
            # Make predictions
            y_pred = self.model.predict(X_test)
            y_pred_proba = self.model.predict_proba(X_test)[:, 1]
            
            # Calculate metrics
            auc_score = roc_auc_score(y_test, y_pred_proba)
            
            # Feature importance
            self.feature_importance = self.model.feature_importances_.tolist()
            
            results = {
                'model_name': self.model_name,
                'n_samples': len(data),
                'n_train': len(X_train),
                'n_test': len(X_test),
                'auc_score': float(auc_score),
                'feature_importance': self.feature_importance
            }
            
            logger.info(f"XGBoost training completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error training XGBoost: {e}")
            raise
    
    def predict(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Predict fraud in new data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            X, _ = self.preprocess_data(data)
            
            # Get predictions and probabilities
            predictions = self.model.predict(X)
            probabilities = self.model.predict_proba(X)[:, 1]
            
            results = {
                'predictions': predictions.tolist(),
                'probabilities': probabilities.tolist(),
                'n_fraud': int(np.sum(predictions)),
                'fraud_rate': float(np.mean(predictions))
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            raise


class AnomalyDetectionEnsemble:
    """Ensemble of multiple anomaly detection models"""
    
    def __init__(self):
        self.models = {}
        self.weights = {}
        self.is_trained = False
    
    def add_model(self, name: str, model: AnomalyDetector, weight: float = 1.0):
        """Add a model to the ensemble"""
        self.models[name] = model
        self.weights[name] = weight
    
    def train_all(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Train all models in the ensemble"""
        results = {}
        
        for name, model in self.models.items():
            try:
                logger.info(f"Training model: {name}")
                result = model.train(data)
                results[name] = result
            except Exception as e:
                logger.error(f"Error training {name}: {e}")
                results[name] = {'error': str(e)}
        
        self.is_trained = all(model.is_trained for model in self.models.values())
        return results
    
    def predict_ensemble(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Make ensemble predictions"""
        if not self.is_trained:
            raise ValueError("All models must be trained before making ensemble predictions")
        
        predictions = {}
        scores = {}
        
        for name, model in self.models.items():
            try:
                result = model.predict(data)
                predictions[name] = result['predictions']
                scores[name] = result.get('anomaly_scores', result.get('probabilities', []))
            except Exception as e:
                logger.error(f"Error predicting with {name}: {e}")
                continue
        
        # Calculate weighted ensemble predictions
        if predictions:
            # Convert to numpy arrays
            pred_arrays = [np.array(pred) for pred in predictions.values()]
            weight_arrays = [self.weights[name] for name in predictions.keys()]
            
            # Calculate weighted average
            ensemble_pred = np.average(pred_arrays, axis=0, weights=weight_arrays)
            ensemble_pred = (ensemble_pred > 0.5).astype(int)
            
            # Calculate ensemble scores
            if scores:
                score_arrays = [np.array(score) for score in scores.values()]
                ensemble_scores = np.average(score_arrays, axis=0, weights=weight_arrays)
            else:
                ensemble_scores = ensemble_pred.astype(float)
            
            return {
                'ensemble_predictions': ensemble_pred.tolist(),
                'ensemble_scores': ensemble_scores.tolist(),
                'individual_predictions': predictions,
                'individual_scores': scores,
                'n_anomalies': int(np.sum(ensemble_pred)),
                'anomaly_rate': float(np.mean(ensemble_pred))
            }
        
        return {'error': 'No valid predictions available'}

