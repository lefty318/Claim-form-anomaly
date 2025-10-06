"""
Claims service for managing medical claims data
"""

from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from app.db.models import Claim, Patient, Provider, User
from app.schemas.claims import ClaimCreate, ClaimUpdate, ClaimResponse

logger = logging.getLogger(__name__)


class ClaimsService:
    """Service for claims management operations"""
    
    async def get_claims(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        provider_id: Optional[int] = None,
        patient_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        flagged_only: bool = False
    ) -> List[ClaimResponse]:
        """Get claims with optional filters"""
        try:
            db = next(get_db())
            
            query = db.query(Claim)
            
            # Apply filters
            if status:
                query = query.filter(Claim.status == status)
            if provider_id:
                query = query.filter(Claim.provider_id == provider_id)
            if patient_id:
                query = query.filter(Claim.patient_id == patient_id)
            if start_date:
                query = query.filter(Claim.service_date >= start_date)
            if end_date:
                query = query.filter(Claim.service_date <= end_date)
            if flagged_only:
                query = query.filter(Claim.is_flagged == True)
            
            # Apply pagination
            claims = query.offset(skip).limit(limit).all()
            
            # Convert to response format
            result = []
            for claim in claims:
                result.append(ClaimResponse(
                    id=claim.id,
                    claim_id=claim.claim_id,
                    patient_id=claim.patient_id,
                    provider_id=claim.provider_id,
                    created_by=claim.created_by,
                    claim_date=claim.claim_date,
                    service_date=claim.service_date,
                    diagnosis_codes=claim.diagnosis_codes or [],
                    procedure_codes=claim.procedure_codes or [],
                    billing_amount=claim.billing_amount,
                    allowed_amount=claim.allowed_amount,
                    copay_amount=claim.copay_amount,
                    deductible_amount=claim.deductible_amount,
                    coinsurance_amount=claim.coinsurance_amount,
                    insurance_company=claim.insurance_company,
                    policy_number=claim.policy_number,
                    group_number=claim.group_number,
                    fraud_score=claim.fraud_score,
                    anomaly_score=claim.anomaly_score,
                    is_flagged=claim.is_flagged,
                    flag_reasons=claim.flag_reasons or [],
                    status=claim.status,
                    review_notes=claim.review_notes,
                    reviewed_by=claim.reviewed_by,
                    reviewed_at=claim.reviewed_at,
                    created_at=claim.created_at,
                    updated_at=claim.updated_at
                ))
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting claims: {e}")
            return []
        finally:
            db.close()
    
    async def get_claim(self, claim_id: int, user_id: int) -> Optional[ClaimResponse]:
        """Get specific claim by ID"""
        try:
            db = next(get_db())
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            
            if not claim:
                return None
            
            return ClaimResponse(
                id=claim.id,
                claim_id=claim.claim_id,
                patient_id=claim.patient_id,
                provider_id=claim.provider_id,
                created_by=claim.created_by,
                claim_date=claim.claim_date,
                service_date=claim.service_date,
                diagnosis_codes=claim.diagnosis_codes or [],
                procedure_codes=claim.procedure_codes or [],
                billing_amount=claim.billing_amount,
                allowed_amount=claim.allowed_amount,
                copay_amount=claim.copay_amount,
                deductible_amount=claim.deductible_amount,
                coinsurance_amount=claim.coinsurance_amount,
                insurance_company=claim.insurance_company,
                policy_number=claim.policy_number,
                group_number=claim.group_number,
                fraud_score=claim.fraud_score,
                anomaly_score=claim.anomaly_score,
                is_flagged=claim.is_flagged,
                flag_reasons=claim.flag_reasons or [],
                status=claim.status,
                review_notes=claim.review_notes,
                reviewed_by=claim.reviewed_by,
                reviewed_at=claim.reviewed_at,
                created_at=claim.created_at,
                updated_at=claim.updated_at
            )
            
        except Exception as e:
            logger.error(f"Error getting claim {claim_id}: {e}")
            return None
        finally:
            db.close()
    
    async def create_claim(self, claim_data: ClaimCreate, user_id: int) -> ClaimResponse:
        """Create a new claim"""
        try:
            db = next(get_db())
            
            # Create claim object
            db_claim = Claim(
                claim_id=claim_data.claim_id,
                patient_id=claim_data.patient_id,
                provider_id=claim_data.provider_id,
                created_by=user_id,
                claim_date=claim_data.claim_date,
                service_date=claim_data.service_date,
                diagnosis_codes=claim_data.diagnosis_codes or [],
                procedure_codes=claim_data.procedure_codes or [],
                billing_amount=claim_data.billing_amount,
                allowed_amount=claim_data.allowed_amount,
                copay_amount=claim_data.copay_amount,
                deductible_amount=claim_data.deductible_amount,
                coinsurance_amount=claim_data.coinsurance_amount,
                insurance_company=claim_data.insurance_company,
                policy_number=claim_data.policy_number,
                group_number=claim_data.group_number,
                status="pending"
            )
            
            db.add(db_claim)
            db.commit()
            db.refresh(db_claim)
            
            logger.info(f"Claim created: {db_claim.claim_id}")
            
            return ClaimResponse(
                id=db_claim.id,
                claim_id=db_claim.claim_id,
                patient_id=db_claim.patient_id,
                provider_id=db_claim.provider_id,
                created_by=db_claim.created_by,
                claim_date=db_claim.claim_date,
                service_date=db_claim.service_date,
                diagnosis_codes=db_claim.diagnosis_codes or [],
                procedure_codes=db_claim.procedure_codes or [],
                billing_amount=db_claim.billing_amount,
                allowed_amount=db_claim.allowed_amount,
                copay_amount=db_claim.copay_amount,
                deductible_amount=db_claim.deductible_amount,
                coinsurance_amount=db_claim.coinsurance_amount,
                insurance_company=db_claim.insurance_company,
                policy_number=db_claim.policy_number,
                group_number=db_claim.group_number,
                fraud_score=db_claim.fraud_score,
                anomaly_score=db_claim.anomaly_score,
                is_flagged=db_claim.is_flagged,
                flag_reasons=db_claim.flag_reasons or [],
                status=db_claim.status,
                review_notes=db_claim.review_notes,
                reviewed_by=db_claim.reviewed_by,
                reviewed_at=db_claim.reviewed_at,
                created_at=db_claim.created_at,
                updated_at=db_claim.updated_at
            )
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating claim: {e}")
            raise
        finally:
            db.close()
    
    async def update_claim(self, claim_id: int, claim_data: ClaimUpdate, user_id: int) -> Optional[ClaimResponse]:
        """Update an existing claim"""
        try:
            db = next(get_db())
            
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            if not claim:
                return None
            
            # Update fields
            for field, value in claim_data.dict(exclude_unset=True).items():
                setattr(claim, field, value)
            
            claim.updated_at = datetime.utcnow()
            
            db.commit()
            db.refresh(claim)
            
            logger.info(f"Claim updated: {claim_id}")
            
            return ClaimResponse(
                id=claim.id,
                claim_id=claim.claim_id,
                patient_id=claim.patient_id,
                provider_id=claim.provider_id,
                created_by=claim.created_by,
                claim_date=claim.claim_date,
                service_date=claim.service_date,
                diagnosis_codes=claim.diagnosis_codes or [],
                procedure_codes=claim.procedure_codes or [],
                billing_amount=claim.billing_amount,
                allowed_amount=claim.allowed_amount,
                copay_amount=claim.copay_amount,
                deductible_amount=claim.deductible_amount,
                coinsurance_amount=claim.coinsurance_amount,
                insurance_company=claim.insurance_company,
                policy_number=claim.policy_number,
                group_number=claim.group_number,
                fraud_score=claim.fraud_score,
                anomaly_score=claim.anomaly_score,
                is_flagged=claim.is_flagged,
                flag_reasons=claim.flag_reasons or [],
                status=claim.status,
                review_notes=claim.review_notes,
                reviewed_by=claim.reviewed_by,
                reviewed_at=claim.reviewed_at,
                created_at=claim.created_at,
                updated_at=claim.updated_at
            )
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating claim {claim_id}: {e}")
            raise
        finally:
            db.close()
    
    async def delete_claim(self, claim_id: int, user_id: int) -> bool:
        """Delete a claim (soft delete)"""
        try:
            db = next(get_db())
            
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            if not claim:
                return False
            
            # Soft delete by updating status
            claim.status = "deleted"
            claim.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"Claim deleted: {claim_id}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting claim {claim_id}: {e}")
            return False
        finally:
            db.close()
    
    async def get_claim_anomalies(self, claim_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """Get anomaly detection results for a specific claim"""
        try:
            db = next(get_db())
            
            anomalies = db.query(AnomalyDetection).filter(
                AnomalyDetection.claim_id == claim_id
            ).all()
            
            if not anomalies:
                return None
            
            result = {
                'claim_id': claim_id,
                'anomalies': []
            }
            
            for anomaly in anomalies:
                result['anomalies'].append({
                    'id': anomaly.id,
                    'model_name': anomaly.model_name,
                    'model_version': anomaly.model_version,
                    'anomaly_type': anomaly.anomaly_type,
                    'score': anomaly.score,
                    'threshold': anomaly.threshold,
                    'is_anomaly': anomaly.is_anomaly,
                    'details': anomaly.details or {},
                    'created_at': anomaly.created_at.isoformat()
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting claim anomalies {claim_id}: {e}")
            return None
        finally:
            db.close()
    
    async def review_claim(
        self, 
        claim_id: int, 
        review_notes: str, 
        status: str, 
        reviewed_by: int
    ) -> bool:
        """Review and update claim status"""
        try:
            db = next(get_db())
            
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            if not claim:
                return False
            
            claim.review_notes = review_notes
            claim.status = status
            claim.reviewed_by = reviewed_by
            claim.reviewed_at = datetime.utcnow()
            claim.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"Claim reviewed: {claim_id}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error reviewing claim {claim_id}: {e}")
            return False
        finally:
            db.close()
    
    async def get_claims_statistics(
        self, 
        user_id: int, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, Any]:
        """Get claims statistics for the specified period"""
        try:
            db = next(get_db())
            
            # Get claims in date range
            claims = db.query(Claim).filter(
                Claim.service_date >= start_date,
                Claim.service_date <= end_date
            ).all()
            
            total_claims = len(claims)
            flagged_claims = sum(1 for c in claims if c.is_flagged)
            total_billing = sum(c.billing_amount for c in claims)
            
            return {
                'total_claims': total_claims,
                'flagged_claims': flagged_claims,
                'fraud_rate': flagged_claims / total_claims if total_claims > 0 else 0,
                'total_billing': total_billing,
                'average_claim_amount': total_billing / total_claims if total_claims > 0 else 0,
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting claims statistics: {e}")
            return {}
        finally:
            db.close()
    
    async def get_top_risk_providers(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top risk providers based on anomaly scores"""
        try:
            db = next(get_db())
            
            # Get providers with their risk scores
            providers = db.query(Provider).order_by(Provider.risk_score.desc()).limit(limit).all()
            
            result = []
            for provider in providers:
                result.append({
                    'provider_id': provider.provider_id,
                    'name': provider.name,
                    'risk_score': provider.risk_score,
                    'specialty': provider.specialty,
                    'is_active': provider.is_active
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting top risk providers: {e}")
            return []
        finally:
            db.close()
    
    async def get_patient_claim_history(
        self, 
        patient_id: int, 
        user_id: int, 
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get claim history for a specific patient"""
        try:
            db = next(get_db())
            
            claims = db.query(Claim).filter(
                Claim.patient_id == patient_id
            ).order_by(Claim.service_date.desc()).limit(limit).all()
            
            result = []
            for claim in claims:
                result.append({
                    'claim_id': claim.id,
                    'claim_number': claim.claim_id,
                    'service_date': claim.service_date.isoformat(),
                    'billing_amount': claim.billing_amount,
                    'status': claim.status,
                    'is_flagged': claim.is_flagged,
                    'fraud_score': claim.fraud_score
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting patient claim history: {e}")
            return []
        finally:
            db.close()
