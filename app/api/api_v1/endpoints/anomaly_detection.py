"""
Anomaly detection endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, timedelta

from app.services.anomaly_service import AnomalyDetectionService
from app.api.api_v1.deps import get_current_user
from app.db.models import User
from app.schemas.anomaly import AnomalyDetectionRequest, AnomalyDetectionResponse

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
anomaly_service = AnomalyDetectionService()


@router.post("/detect", response_model=AnomalyDetectionResponse)
async def detect_anomalies(
    request: AnomalyDetectionRequest,
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """Detect anomalies in medical claims data"""
    try:
        logger.info(f"Starting anomaly detection for user {current_user.id}")
        
        # Run anomaly detection
        results = await anomaly_service.detect_anomalies_batch(
            claim_ids=request.claim_ids,
            models=request.models,
            user_id=current_user.id
        )
        
        # Store results in background
        if background_tasks:
            background_tasks.add_task(
                anomaly_service.store_detection_results,
                results,
                current_user.id
            )
        
        return AnomalyDetectionResponse(
            detection_id=results['detection_id'],
            total_claims=results['total_claims'],
            anomalies_detected=results['anomalies_detected'],
            anomaly_rate=results['anomaly_rate'],
            results=results['results'],
            models_used=results['models_used'],
            processing_time=results['processing_time']
        )
        
    except Exception as e:
        logger.error(f"Error in anomaly detection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/results/{detection_id}")
async def get_detection_results(
    detection_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get results of a specific anomaly detection run"""
    try:
        results = await anomaly_service.get_detection_results(detection_id, current_user.id)
        
        if not results:
            raise HTTPException(status_code=404, detail="Detection results not found")
        
        return JSONResponse(results)
        
    except Exception as e:
        logger.error(f"Error getting detection results: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_detection_history(
    current_user: User = Depends(get_current_user),
    limit: int = 50,
    offset: int = 0
):
    """Get user's anomaly detection history"""
    try:
        history = await anomaly_service.get_detection_history(
            user_id=current_user.id,
            limit=limit,
            offset=offset
        )
        
        return JSONResponse(history)
        
    except Exception as e:
        logger.error(f"Error getting detection history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train")
async def train_models(
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """Train anomaly detection models with latest data"""
    try:
        if not current_user.is_admin:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Start training in background
        if background_tasks:
            background_tasks.add_task(
                anomaly_service.train_all_models,
                current_user.id
            )
        
        return JSONResponse({
            "message": "Model training started",
            "status": "training"
        })
        
    except Exception as e:
        logger.error(f"Error starting model training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/status")
async def get_models_status(
    current_user: User = Depends(get_current_user)
):
    """Get status of all anomaly detection models"""
    try:
        status = await anomaly_service.get_models_status()
        return JSONResponse(status)
        
    except Exception as e:
        logger.error(f"Error getting models status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_anomaly_statistics(
    current_user: User = Depends(get_current_user),
    days: int = 30
):
    """Get anomaly detection statistics for the specified period"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        stats = await anomaly_service.get_anomaly_statistics(
            start_date=start_date,
            end_date=end_date,
            user_id=current_user.id
        )
        
        return JSONResponse(stats)
        
    except Exception as e:
        logger.error(f"Error getting anomaly statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/flag/{claim_id}")
async def flag_claim(
    claim_id: int,
    reason: str,
    current_user: User = Depends(get_current_user)
):
    """Flag a specific claim for manual review"""
    try:
        result = await anomaly_service.flag_claim(
            claim_id=claim_id,
            reason=reason,
            user_id=current_user.id
        )
        
        return JSONResponse({
            "message": "Claim flagged successfully",
            "claim_id": claim_id,
            "flagged_by": current_user.id,
            "reason": reason
        })
        
    except Exception as e:
        logger.error(f"Error flagging claim: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/unflag/{claim_id}")
async def unflag_claim(
    claim_id: int,
    current_user: User = Depends(get_current_user)
):
    """Remove flag from a specific claim"""
    try:
        result = await anomaly_service.unflag_claim(
            claim_id=claim_id,
            user_id=current_user.id
        )
        
        return JSONResponse({
            "message": "Claim unflagged successfully",
            "claim_id": claim_id,
            "unflagged_by": current_user.id
        })
        
    except Exception as e:
        logger.error(f"Error unflagging claim: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/flagged")
async def get_flagged_claims(
    current_user: User = Depends(get_current_user),
    limit: int = 50,
    offset: int = 0
):
    """Get all flagged claims for review"""
    try:
        flagged_claims = await anomaly_service.get_flagged_claims(
            user_id=current_user.id,
            limit=limit,
            offset=offset
        )
        
        return JSONResponse(flagged_claims)
        
    except Exception as e:
        logger.error(f"Error getting flagged claims: {e}")
        raise HTTPException(status_code=500, detail=str(e))

