"""
Reports-related Pydantic schemas
"""

from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ReportType(str, Enum):
    """Report type enumeration"""
    ANOMALY_SUMMARY = "anomaly_summary"
    FRAUD_ANALYSIS = "fraud_analysis"
    PROVIDER_RISK = "provider_risk"
    PATIENT_HISTORY = "patient_history"
    COMPREHENSIVE = "comprehensive"
    CUSTOM = "custom"


class ReportStatus(str, Enum):
    """Report status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ReportRequest(BaseModel):
    """Schema for report generation request"""
    report_type: ReportType
    start_date: datetime
    end_date: datetime
    filters: Optional[Dict[str, Any]] = {}
    format: str = "pdf"  # pdf, excel, csv
    include_charts: bool = True
    include_details: bool = True
    
    @validator('format')
    def validate_format(cls, v):
        valid_formats = ["pdf", "excel", "csv"]
        if v not in valid_formats:
            raise ValueError(f"Invalid format: {v}. Must be one of {valid_formats}")
        return v


class ReportResponse(BaseModel):
    """Schema for report response"""
    report_id: str
    report_type: str
    status: str
    created_at: datetime
    file_path: Optional[str] = None
    summary: Optional[Dict[str, Any]] = None
    file_size: Optional[int] = None
    download_url: Optional[str] = None


class ReportSummary(BaseModel):
    """Schema for report summary"""
    total_claims: int
    anomalies_detected: int
    fraud_cases: int
    total_billing_amount: float
    potential_savings: float
    top_risk_providers: List[Dict[str, Any]]
    top_anomaly_types: List[Dict[str, Any]]
    geographic_distribution: Dict[str, Any]
    time_period: Dict[str, datetime]


class DashboardMetrics(BaseModel):
    """Schema for dashboard metrics"""
    total_claims: int
    flagged_claims: int
    fraud_rate: float
    anomaly_rate: float
    total_billing: float
    average_claim_amount: float
    processing_time: float
    model_accuracy: float


class TrendData(BaseModel):
    """Schema for trend data"""
    date: datetime
    value: float
    label: str


class ChartData(BaseModel):
    """Schema for chart data"""
    labels: List[str]
    datasets: List[Dict[str, Any]]
    chart_type: str
    title: str


class GeographicData(BaseModel):
    """Schema for geographic data"""
    location: str
    latitude: float
    longitude: float
    anomaly_count: int
    fraud_count: int
    risk_score: float


class ProviderAnalytics(BaseModel):
    """Schema for provider analytics"""
    provider_id: str
    provider_name: str
    total_claims: int
    flagged_claims: int
    fraud_rate: float
    risk_score: float
    billing_amount: float
    trend: str  # increasing, decreasing, stable


class ExportRequest(BaseModel):
    """Schema for data export request"""
    data_type: str  # anomalies, claims, providers, patients
    format: str = "csv"
    filters: Optional[Dict[str, Any]] = {}
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    include_headers: bool = True


class ExportResponse(BaseModel):
    """Schema for export response"""
    export_id: str
    file_path: str
    file_size: int
    record_count: int
    created_at: datetime
    download_url: str


class AlertData(BaseModel):
    """Schema for alert data"""
    alert_id: int
    alert_type: str
    severity: str
    title: str
    message: str
    claim_id: Optional[int] = None
    provider_id: Optional[str] = None
    created_at: datetime
    is_read: bool
    action_required: bool


class ModelPerformanceData(BaseModel):
    """Schema for model performance data"""
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc_score: float
    last_updated: datetime
    training_samples: int
    validation_samples: int
    drift_score: Optional[float] = None


class RealTimeStats(BaseModel):
    """Schema for real-time statistics"""
    active_detections: int
    claims_processed_today: int
    anomalies_detected_today: int
    average_processing_time: float
    system_status: str
    last_model_update: datetime
    queue_size: int

