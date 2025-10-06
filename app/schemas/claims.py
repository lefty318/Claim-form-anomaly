"""
Claims-related Pydantic schemas
"""

from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime


class PatientBase(BaseModel):
    """Base patient schema"""
    patient_id: str
    first_name: str
    last_name: str
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    insurance_id: Optional[str] = None


class PatientCreate(PatientBase):
    """Schema for creating a new patient"""
    pass


class PatientResponse(PatientBase):
    """Schema for patient response"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ProviderBase(BaseModel):
    """Base provider schema"""
    provider_id: str
    name: str
    npi: Optional[str] = None
    specialty: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None


class ProviderCreate(ProviderBase):
    """Schema for creating a new provider"""
    pass


class ProviderResponse(ProviderBase):
    """Schema for provider response"""
    id: int
    is_active: bool
    risk_score: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ClaimBase(BaseModel):
    """Base claim schema"""
    claim_id: str
    claim_date: datetime
    service_date: datetime
    diagnosis_codes: Optional[List[str]] = []
    procedure_codes: Optional[List[str]] = []
    billing_amount: float
    allowed_amount: Optional[float] = None
    copay_amount: Optional[float] = None
    deductible_amount: Optional[float] = None
    coinsurance_amount: Optional[float] = None
    insurance_company: Optional[str] = None
    policy_number: Optional[str] = None
    group_number: Optional[str] = None


class ClaimCreate(ClaimBase):
    """Schema for creating a new claim"""
    patient_id: int
    provider_id: int
    
    @validator('billing_amount')
    def validate_billing_amount(cls, v):
        if v < 0:
            raise ValueError('Billing amount cannot be negative')
        return v


class ClaimUpdate(BaseModel):
    """Schema for updating a claim"""
    billing_amount: Optional[float] = None
    allowed_amount: Optional[float] = None
    copay_amount: Optional[float] = None
    deductible_amount: Optional[float] = None
    coinsurance_amount: Optional[float] = None
    diagnosis_codes: Optional[List[str]] = None
    procedure_codes: Optional[List[str]] = None
    review_notes: Optional[str] = None
    status: Optional[str] = None


class ClaimResponse(ClaimBase):
    """Schema for claim response"""
    id: int
    patient_id: int
    provider_id: int
    created_by: Optional[int] = None
    fraud_score: float
    anomaly_score: float
    is_flagged: bool
    flag_reasons: Optional[List[str]] = []
    status: str
    review_notes: Optional[str] = None
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Related data
    patient: Optional[PatientResponse] = None
    provider: Optional[ProviderResponse] = None
    
    class Config:
        from_attributes = True


class AnomalyDetectionBase(BaseModel):
    """Base anomaly detection schema"""
    model_name: str
    model_version: str
    anomaly_type: str
    score: float
    threshold: float
    is_anomaly: bool
    details: Optional[Dict[str, Any]] = {}


class AnomalyDetectionCreate(AnomalyDetectionBase):
    """Schema for creating anomaly detection result"""
    claim_id: int


class AnomalyDetectionResponse(AnomalyDetectionBase):
    """Schema for anomaly detection response"""
    id: int
    claim_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ClaimStatistics(BaseModel):
    """Schema for claim statistics"""
    total_claims: int
    flagged_claims: int
    fraud_rate: float
    total_billing_amount: float
    average_claim_amount: float
    top_providers: List[Dict[str, Any]]
    top_diagnoses: List[Dict[str, Any]]
    monthly_trends: List[Dict[str, Any]]


class ProviderRiskProfile(BaseModel):
    """Schema for provider risk profile"""
    provider_id: str
    provider_name: str
    risk_score: float
    total_claims: int
    flagged_claims: int
    fraud_rate: float
    average_claim_amount: float
    billing_volatility: float
    recent_anomalies: List[Dict[str, Any]]


class PatientClaimHistory(BaseModel):
    """Schema for patient claim history"""
    patient_id: str
    patient_name: str
    total_claims: int
    total_billing: float
    flagged_claims: int
    recent_claims: List[ClaimResponse]
    risk_factors: List[str]

