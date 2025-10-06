"""
Anomaly detection-related Pydantic schemas
"""

from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime


class AnomalyDetectionRequest(BaseModel):
    """Schema for anomaly detection request"""
    claim_ids: Optional[List[int]] = None
    models: List[str] = ["isolation_forest", "autoencoder", "xgboost"]
    threshold: Optional[float] = None
    include_details: bool = True
    
    @validator('models')
    def validate_models(cls, v):
        valid_models = ["isolation_forest", "autoencoder", "xgboost", "lightgbm", "ensemble"]
        for model in v:
            if model not in valid_models:
                raise ValueError(f"Invalid model: {model}. Must be one of {valid_models}")
        return v


class AnomalyDetectionResponse(BaseModel):
    """Schema for anomaly detection response"""
    detection_id: str
    total_claims: int
    anomalies_detected: int
    anomaly_rate: float
    results: List[Dict[str, Any]]
    models_used: List[str]
    processing_time: float
    created_at: datetime


class AnomalyResult(BaseModel):
    """Schema for individual anomaly result"""
    claim_id: int
    anomaly_score: float
    is_anomaly: bool
    model_predictions: Dict[str, Any]
    risk_factors: List[str]
    confidence: float
    details: Dict[str, Any]


class ModelPerformance(BaseModel):
    """Schema for model performance metrics"""
    model_name: str
    model_version: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc_score: float
    last_trained: datetime
    training_samples: int
    validation_samples: int


class AnomalyStatistics(BaseModel):
    """Schema for anomaly statistics"""
    total_detections: int
    anomalies_found: int
    false_positives: int
    false_negatives: int
    true_positives: int
    true_negatives: int
    precision: float
    recall: float
    f1_score: float
    accuracy: float


class DetectionHistory(BaseModel):
    """Schema for detection history"""
    detection_id: str
    user_id: int
    total_claims: int
    anomalies_detected: int
    models_used: List[str]
    processing_time: float
    created_at: datetime
    status: str


class FlaggedClaim(BaseModel):
    """Schema for flagged claim"""
    claim_id: int
    patient_id: int
    provider_id: int
    fraud_score: float
    anomaly_score: float
    flag_reasons: List[str]
    flagged_at: datetime
    flagged_by: int
    review_status: str
    review_notes: Optional[str] = None


class RiskAssessment(BaseModel):
    """Schema for risk assessment"""
    claim_id: int
    overall_risk_score: float
    risk_level: str  # low, medium, high, critical
    risk_factors: List[Dict[str, Any]]
    recommendations: List[str]
    confidence: float


class AnomalyTrend(BaseModel):
    """Schema for anomaly trend data"""
    date: datetime
    anomaly_count: int
    fraud_count: int
    total_claims: int
    anomaly_rate: float
    fraud_rate: float


class ModelComparison(BaseModel):
    """Schema for model comparison"""
    models: List[str]
    metrics: Dict[str, Dict[str, float]]
    best_model: str
    comparison_date: datetime


class AnomalyAlert(BaseModel):
    """Schema for anomaly alert"""
    alert_id: int
    claim_id: int
    alert_type: str
    severity: str  # low, medium, high, critical
    message: str
    created_at: datetime
    is_read: bool
    action_required: bool


class BatchDetectionRequest(BaseModel):
    """Schema for batch anomaly detection"""
    file_id: str
    file_type: str
    models: List[str]
    processing_options: Dict[str, Any] = {}


class BatchDetectionResponse(BaseModel):
    """Schema for batch detection response"""
    batch_id: str
    file_id: str
    status: str
    total_records: int
    processed_records: int
    anomalies_found: int
    processing_time: float
    results_file: Optional[str] = None
    created_at: datetime

