"""
SQLAlchemy models for the Medical Claims Anomaly Detection System
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class User(Base):
    """User model for authentication and authorization"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    claims = relationship("Claim", back_populates="created_by_user")


class Patient(Base):
    """Patient information model"""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String(50), unique=True, index=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(DateTime)
    gender = Column(String(10))
    ssn_hash = Column(String(255))  # Hashed for HIPAA compliance
    address = Column(Text)
    phone = Column(String(20))
    email = Column(String(100))
    insurance_id = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    claims = relationship("Claim", back_populates="patient")


class Provider(Base):
    """Healthcare provider information model"""
    __tablename__ = "providers"
    
    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    npi = Column(String(20), unique=True, index=True)  # National Provider Identifier
    specialty = Column(String(100))
    address = Column(Text)
    phone = Column(String(20))
    email = Column(String(100))
    license_number = Column(String(50))
    is_active = Column(Boolean, default=True)
    risk_score = Column(Float, default=0.0)  # Calculated risk score
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    claims = relationship("Claim", back_populates="provider")


class Claim(Base):
    """Medical claim model"""
    __tablename__ = "claims"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), unique=True, index=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    provider_id = Column(Integer, ForeignKey("providers.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # Claim details
    claim_date = Column(DateTime, nullable=False)
    service_date = Column(DateTime, nullable=False)
    diagnosis_codes = Column(JSON)  # List of ICD-10 codes
    procedure_codes = Column(JSON)  # List of CPT codes
    billing_amount = Column(Float, nullable=False)
    allowed_amount = Column(Float)
    copay_amount = Column(Float)
    deductible_amount = Column(Float)
    coinsurance_amount = Column(Float)
    
    # Insurance information
    insurance_company = Column(String(100))
    policy_number = Column(String(50))
    group_number = Column(String(50))
    
    # Anomaly detection results
    fraud_score = Column(Float, default=0.0)
    anomaly_score = Column(Float, default=0.0)
    is_flagged = Column(Boolean, default=False)
    flag_reasons = Column(JSON)  # List of reasons for flagging
    
    # Status and processing
    status = Column(String(20), default="pending")  # pending, approved, denied, under_review
    review_notes = Column(Text)
    reviewed_by = Column(Integer, ForeignKey("users.id"))
    reviewed_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="claims")
    provider = relationship("Provider", back_populates="claims")
    created_by_user = relationship("User", foreign_keys=[created_by])
    reviewed_by_user = relationship("User", foreign_keys=[reviewed_by])
    anomaly_detections = relationship("AnomalyDetection", back_populates="claim")


class AnomalyDetection(Base):
    """Anomaly detection results model"""
    __tablename__ = "anomaly_detections"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(Integer, ForeignKey("claims.id"), nullable=False)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(20))
    anomaly_type = Column(String(50), nullable=False)  # billing, duplicate, diagnosis, provider
    score = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    is_anomaly = Column(Boolean, nullable=False)
    details = Column(JSON)  # Additional model-specific details
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    claim = relationship("Claim", back_populates="anomaly_detections")


class ModelPerformance(Base):
    """ML model performance tracking"""
    __tablename__ = "model_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(20), nullable=False)
    metric_name = Column(String(50), nullable=False)
    metric_value = Column(Float, nullable=False)
    dataset_split = Column(String(20))  # train, validation, test
    evaluation_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    """Audit log for compliance tracking"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(String(50))
    details = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")

