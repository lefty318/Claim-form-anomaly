"""
Anomaly detection service for medical claims fraud detection
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
import uuid
import asyncio

from app.ml.anomaly_detector import (
    IsolationForestDetector, 
    AutoencoderDetector, 
    XGBoostDetector,
    AnomalyDetectionEnsemble
)
from app.ml.data_processor import MedicalClaimsProcessor
from app.db.database import get_db
from app.db.models import Claim, AnomalyDetection, ModelPerformance
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class AnomalyDetectionService:
    """Service for anomaly detection operations"""
    
    def __init__(self):
        self.processor = MedicalClaimsProcessor()
        self.ensemble = AnomalyDetectionEnsemble()
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize anomaly detection models"""
        try:
            # Add models to ensemble
            self.ensemble.add_model("isolation_forest", IsolationForestDetector(), weight=1.0)
            self.ensemble.add_model("autoencoder", AutoencoderDetector(), weight=1.0)
            self.ensemble.add_model("xgboost", XGBoostDetector(), weight=1.0)
            
            logger.info("Anomaly detection models initialized")
        except Exception as e:
            logger.error(f"Error initializing models: {e}")
    
    async def detect_anomalies(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Detect anomalies in claims data"""
        try:
            # Process data
            processed_data = self.processor.process_structured_data(data)
            
            # Run ensemble detection
            results = self.ensemble.predict_ensemble(processed_data)
            
            # Add claim IDs to results
            if 'claim_id' in data.columns:
                results['claim_ids'] = data['claim_id'].tolist()
            
            logger.info(f"Anomaly detection completed: {results['n_anomalies']} anomalies found")
            return results
            
        except Exception as e:
            logger.error(f"Error in anomaly detection: {e}")
            raise
    
    async def detect_anomalies_batch(
        self, 
        claim_ids: List[int], 
        models: List[str], 
        user_id: int
    ) -> Dict[str, Any]:
        """Detect anomalies for a batch of claims"""
        try:
            detection_id = str(uuid.uuid4())
            start_time = datetime.now()
            
            # Get claims data from database
            db = next(get_db())
            claims = db.query(Claim).filter(Claim.id.in_(claim_ids)).all()
            
            if not claims:
                raise ValueError("No claims found for the provided IDs")
            
            # Convert to DataFrame
            claims_data = []
            for claim in claims:
                claims_data.append({
                    'claim_id': claim.id,
                    'patient_id': claim.patient_id,
                    'provider_id': claim.provider_id,
                    'billing_amount': claim.billing_amount,
                    'service_date': claim.service_date,
                    'diagnosis_codes': claim.diagnosis_codes or [],
                    'procedure_codes': claim.procedure_codes or [],
                    'is_fraud': 0  # Placeholder for supervised models
                })
            
            data = pd.DataFrame(claims_data)
            
            # Process data
            processed_data = self.processor.process_structured_data(data)
            
            # Run selected models
            results = {}
            for model_name in models:
                if model_name in self.ensemble.models:
                    model = self.ensemble.models[model_name]
                    model_results = model.predict(processed_data)
                    results[model_name] = model_results
            
            # Calculate ensemble results
            if len(results) > 1:
                ensemble_results = self._calculate_ensemble_results(results)
            else:
                ensemble_results = list(results.values())[0] if results else {}
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                'detection_id': detection_id,
                'total_claims': len(claims),
                'anomalies_detected': ensemble_results.get('n_anomalies', 0),
                'anomaly_rate': ensemble_results.get('anomaly_rate', 0.0),
                'results': ensemble_results,
                'models_used': models,
                'processing_time': processing_time
            }
            
        except Exception as e:
            logger.error(f"Error in batch anomaly detection: {e}")
            raise
        finally:
            db.close()
    
    def _calculate_ensemble_results(self, model_results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate ensemble results from individual model results"""
        try:
            # Get predictions from all models
            predictions = []
            scores = []
            
            for model_name, results in model_results.items():
                if 'predictions' in results:
                    predictions.append(np.array(results['predictions']))
                if 'anomaly_scores' in results:
                    scores.append(np.array(results['anomaly_scores']))
                elif 'probabilities' in results:
                    scores.append(np.array(results['probabilities']))
            
            if not predictions:
                return {}
            
            # Calculate ensemble predictions (majority vote)
            predictions_array = np.array(predictions)
            ensemble_predictions = (np.mean(predictions_array, axis=0) > 0.5).astype(int)
            
            # Calculate ensemble scores (average)
            if scores:
                scores_array = np.array(scores)
                ensemble_scores = np.mean(scores_array, axis=0)
            else:
                ensemble_scores = ensemble_predictions.astype(float)
            
            return {
                'predictions': ensemble_predictions.tolist(),
                'anomaly_scores': ensemble_scores.tolist(),
                'n_anomalies': int(np.sum(ensemble_predictions)),
                'anomaly_rate': float(np.mean(ensemble_predictions))
            }
            
        except Exception as e:
            logger.error(f"Error calculating ensemble results: {e}")
            return {}
    
    async def train_all_models(self, user_id: int) -> Dict[str, Any]:
        """Train all anomaly detection models"""
        try:
            # Get training data from database
            db = next(get_db())
            claims = db.query(Claim).limit(10000).all()  # Limit for training
            
            if not claims:
                raise ValueError("No training data available")
            
            # Convert to DataFrame
            training_data = []
            for claim in claims:
                training_data.append({
                    'patient_id': claim.patient_id,
                    'provider_id': claim.provider_id,
                    'billing_amount': claim.billing_amount,
                    'service_date': claim.service_date,
                    'diagnosis_codes': claim.diagnosis_codes or [],
                    'procedure_codes': claim.procedure_codes or [],
                    'is_fraud': 1 if claim.is_flagged else 0
                })
            
            data = pd.DataFrame(training_data)
            processed_data = self.processor.process_structured_data(data)
            
            # Train ensemble models
            training_results = self.ensemble.train_all(processed_data)
            
            # Save models
            for model_name, model in self.ensemble.models.items():
                if model.is_trained:
                    model.save_model("./models")
            
            logger.info(f"Model training completed for user {user_id}")
            
            return {
                'status': 'completed',
                'models_trained': list(training_results.keys()),
                'training_results': training_results
            }
            
        except Exception as e:
            logger.error(f"Error training models: {e}")
            raise
        finally:
            db.close()
    
    async def get_detection_results(self, detection_id: str, user_id: int) -> Optional[Dict[str, Any]]:
        """Get results of a specific detection run"""
        try:
            # This would typically query a database for stored results
            # For now, return a placeholder
            return {
                'detection_id': detection_id,
                'status': 'completed',
                'message': 'Detection results retrieved successfully'
            }
            
        except Exception as e:
            logger.error(f"Error getting detection results: {e}")
            return None
    
    async def get_detection_history(
        self, 
        user_id: int, 
        limit: int = 50, 
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get user's detection history"""
        try:
            # This would typically query a database
            # For now, return empty list
            return []
            
        except Exception as e:
            logger.error(f"Error getting detection history: {e}")
            return []
    
    async def get_models_status(self) -> Dict[str, Any]:
        """Get status of all models"""
        try:
            status = {}
            for name, model in self.ensemble.models.items():
                status[name] = {
                    'is_trained': model.is_trained,
                    'model_name': model.model_name,
                    'model_version': model.model_version
                }
            
            return status
            
        except Exception as e:
            logger.error(f"Error getting models status: {e}")
            return {}
    
    async def get_anomaly_statistics(
        self, 
        start_date: datetime, 
        end_date: datetime, 
        user_id: int
    ) -> Dict[str, Any]:
        """Get anomaly detection statistics"""
        try:
            db = next(get_db())
            
            # Query anomaly detections in date range
            anomalies = db.query(AnomalyDetection).filter(
                AnomalyDetection.created_at >= start_date,
                AnomalyDetection.created_at <= end_date
            ).all()
            
            total_detections = len(anomalies)
            anomalies_found = sum(1 for a in anomalies if a.is_anomaly)
            
            return {
                'total_detections': total_detections,
                'anomalies_found': anomalies_found,
                'anomaly_rate': anomalies_found / total_detections if total_detections > 0 else 0,
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting anomaly statistics: {e}")
            return {}
        finally:
            db.close()
    
    async def flag_claim(self, claim_id: int, reason: str, user_id: int) -> bool:
        """Flag a claim for manual review"""
        try:
            db = next(get_db())
            
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            if not claim:
                return False
            
            claim.is_flagged = True
            if not claim.flag_reasons:
                claim.flag_reasons = []
            claim.flag_reasons.append(reason)
            
            db.commit()
            
            logger.info(f"Claim {claim_id} flagged by user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error flagging claim: {e}")
            return False
        finally:
            db.close()
    
    async def unflag_claim(self, claim_id: int, user_id: int) -> bool:
        """Remove flag from a claim"""
        try:
            db = next(get_db())
            
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            if not claim:
                return False
            
            claim.is_flagged = False
            claim.flag_reasons = []
            
            db.commit()
            
            logger.info(f"Claim {claim_id} unflagged by user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error unflagging claim: {e}")
            return False
        finally:
            db.close()
    
    async def get_flagged_claims(
        self, 
        user_id: int, 
        limit: int = 50, 
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get flagged claims for review"""
        try:
            db = next(get_db())
            
            claims = db.query(Claim).filter(
                Claim.is_flagged == True
            ).offset(offset).limit(limit).all()
            
            result = []
            for claim in claims:
                result.append({
                    'claim_id': claim.id,
                    'patient_id': claim.patient_id,
                    'provider_id': claim.provider_id,
                    'billing_amount': claim.billing_amount,
                    'fraud_score': claim.fraud_score,
                    'anomaly_score': claim.anomaly_score,
                    'flag_reasons': claim.flag_reasons or [],
                    'created_at': claim.created_at.isoformat()
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting flagged claims: {e}")
            return []
        finally:
            db.close()
    
    async def store_results(
        self, 
        file_id: str, 
        results: Dict[str, Any], 
        user_id: int
    ) -> bool:
        """Store detection results in database"""
        try:
            # This would typically store results in database
            # For now, just log the action
            logger.info(f"Results stored for file {file_id} by user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing results: {e}")
            return False
    
    async def store_error(self, file_id: str, error: str, user_id: int) -> bool:
        """Store processing error"""
        try:
            logger.error(f"Processing error for file {file_id}: {error}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing error: {e}")
            return False

