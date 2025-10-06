"""
Claims management endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from app.services.claims_service import ClaimsService
from app.api.api_v1.deps import get_current_user
from app.db.models import User
from app.schemas.claims import ClaimResponse, ClaimCreate, ClaimUpdate

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
claims_service = ClaimsService()


@router.get("/", response_model=List[ClaimResponse])
async def get_claims(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    provider_id: Optional[int] = None,
    patient_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    flagged_only: bool = False
):
    """Get list of medical claims with optional filters"""
    try:
        claims = await claims_service.get_claims(
            user_id=current_user.id,
            skip=skip,
            limit=limit,
            status=status,
            provider_id=provider_id,
            patient_id=patient_id,
            start_date=start_date,
            end_date=end_date,
            flagged_only=flagged_only
        )
        
        return claims
        
    except Exception as e:
        logger.error(f"Error getting claims: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{claim_id}", response_model=ClaimResponse)
async def get_claim(
    claim_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get specific claim by ID"""
    try:
        claim = await claims_service.get_claim(claim_id, current_user.id)
        
        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        return claim
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/", response_model=ClaimResponse)
async def create_claim(
    claim_data: ClaimCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new medical claim"""
    try:
        claim = await claims_service.create_claim(claim_data, current_user.id)
        
        logger.info(f"New claim created: {claim.claim_id} by user {current_user.id}")
        
        return claim
        
    except Exception as e:
        logger.error(f"Error creating claim: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{claim_id}", response_model=ClaimResponse)
async def update_claim(
    claim_id: int,
    claim_data: ClaimUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update an existing claim"""
    try:
        claim = await claims_service.update_claim(claim_id, claim_data, current_user.id)
        
        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        logger.info(f"Claim updated: {claim_id} by user {current_user.id}")
        
        return claim
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{claim_id}")
async def delete_claim(
    claim_id: int,
    current_user: User = Depends(get_current_user)
):
    """Delete a claim (soft delete)"""
    try:
        success = await claims_service.delete_claim(claim_id, current_user.id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        logger.info(f"Claim deleted: {claim_id} by user {current_user.id}")
        
        return {"message": "Claim deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{claim_id}/anomalies")
async def get_claim_anomalies(
    claim_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get anomaly detection results for a specific claim"""
    try:
        anomalies = await claims_service.get_claim_anomalies(claim_id, current_user.id)
        
        if not anomalies:
            raise HTTPException(status_code=404, detail="No anomalies found for this claim")
        
        return JSONResponse(anomalies)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting claim anomalies {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{claim_id}/review")
async def review_claim(
    claim_id: int,
    review_notes: str,
    status: str,
    current_user: User = Depends(get_current_user)
):
    """Review and update claim status"""
    try:
        valid_statuses = ["approved", "denied", "under_review", "pending"]
        if status not in valid_statuses:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Must be one of: {valid_statuses}"
            )
        
        result = await claims_service.review_claim(
            claim_id=claim_id,
            review_notes=review_notes,
            status=status,
            reviewed_by=current_user.id
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        logger.info(f"Claim reviewed: {claim_id} by user {current_user.id}")
        
        return JSONResponse({
            "message": "Claim review completed",
            "claim_id": claim_id,
            "status": status,
            "reviewed_by": current_user.id
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reviewing claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics/summary")
async def get_claims_statistics(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get claims statistics summary"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        stats = await claims_service.get_claims_statistics(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return JSONResponse(stats)
        
    except Exception as e:
        logger.error(f"Error getting claims statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers/top-risk")
async def get_top_risk_providers(
    current_user: User = Depends(get_current_user),
    limit: int = Query(10, ge=1, le=50)
):
    """Get top risk providers based on anomaly scores"""
    try:
        providers = await claims_service.get_top_risk_providers(
            user_id=current_user.id,
            limit=limit
        )
        
        return JSONResponse(providers)
        
    except Exception as e:
        logger.error(f"Error getting top risk providers: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patients/{patient_id}/history")
async def get_patient_claim_history(
    patient_id: int,
    current_user: User = Depends(get_current_user),
    limit: int = Query(50, ge=1, le=200)
):
    """Get claim history for a specific patient"""
    try:
        history = await claims_service.get_patient_claim_history(
            patient_id=patient_id,
            user_id=current_user.id,
            limit=limit
        )
        
        return JSONResponse(history)
        
    except Exception as e:
        logger.error(f"Error getting patient claim history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

