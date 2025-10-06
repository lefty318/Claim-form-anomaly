"""
Dashboard and analytics endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from app.services.dashboard_service import DashboardService
from app.api.api_v1.deps import get_current_user
from app.db.models import User

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
dashboard_service = DashboardService()


@router.get("/overview")
async def get_dashboard_overview(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get dashboard overview with key metrics"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        overview = await dashboard_service.get_dashboard_overview(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return overview
        
    except Exception as e:
        logger.error(f"Error getting dashboard overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/summary")
async def get_metrics_summary(
    current_user: User = Depends(get_current_user),
    period: str = Query("30d", regex="^(7d|30d|90d|1y)$")
):
    """Get summary metrics for the specified period"""
    try:
        metrics = await dashboard_service.get_metrics_summary(
            user_id=current_user.id,
            period=period
        )
        
        return metrics
        
    except Exception as e:
        logger.error(f"Error getting metrics summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/charts/anomaly-trends")
async def get_anomaly_trends_chart(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=7, le=365),
    granularity: str = Query("daily", regex="^(daily|weekly|monthly)$")
):
    """Get anomaly trends data for charts"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        trends = await dashboard_service.get_anomaly_trends_chart(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date,
            granularity=granularity
        )
        
        return trends
        
    except Exception as e:
        logger.error(f"Error getting anomaly trends chart: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/charts/fraud-distribution")
async def get_fraud_distribution_chart(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get fraud distribution data for charts"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        distribution = await dashboard_service.get_fraud_distribution_chart(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return distribution
        
    except Exception as e:
        logger.error(f"Error getting fraud distribution chart: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/charts/provider-risk")
async def get_provider_risk_chart(
    current_user: User = Depends(get_current_user),
    limit: int = Query(10, ge=1, le=50)
):
    """Get provider risk data for charts"""
    try:
        risk_data = await dashboard_service.get_provider_risk_chart(
            user_id=current_user.id,
            limit=limit
        )
        
        return risk_data
        
    except Exception as e:
        logger.error(f"Error getting provider risk chart: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/charts/claim-amounts")
async def get_claim_amounts_chart(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get claim amounts distribution for charts"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        amounts = await dashboard_service.get_claim_amounts_chart(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return amounts
        
    except Exception as e:
        logger.error(f"Error getting claim amounts chart: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts/recent")
async def get_recent_alerts(
    current_user: User = Depends(get_current_user),
    limit: int = Query(20, ge=1, le=100)
):
    """Get recent alerts and notifications"""
    try:
        alerts = await dashboard_service.get_recent_alerts(
            user_id=current_user.id,
            limit=limit
        )
        
        return alerts
        
    except Exception as e:
        logger.error(f"Error getting recent alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts/high-risk")
async def get_high_risk_alerts(
    current_user: User = Depends(get_current_user),
    limit: int = Query(10, ge=1, le=50)
):
    """Get high-risk alerts requiring immediate attention"""
    try:
        alerts = await dashboard_service.get_high_risk_alerts(
            user_id=current_user.id,
            limit=limit
        )
        
        return alerts
        
    except Exception as e:
        logger.error(f"Error getting high-risk alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/model-metrics")
async def get_model_performance_metrics(
    current_user: User = Depends(get_current_user)
):
    """Get ML model performance metrics"""
    try:
        metrics = await dashboard_service.get_model_performance_metrics(
            user_id=current_user.id
        )
        
        return metrics
        
    except Exception as e:
        logger.error(f"Error getting model performance metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/accuracy-trends")
async def get_accuracy_trends(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=7, le=365)
):
    """Get model accuracy trends over time"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        trends = await dashboard_service.get_accuracy_trends(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return trends
        
    except Exception as e:
        logger.error(f"Error getting accuracy trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/geographic/heatmap")
async def get_geographic_heatmap(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get geographic heatmap data for fraud distribution"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        heatmap = await dashboard_service.get_geographic_heatmap(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return heatmap
        
    except Exception as e:
        logger.error(f"Error getting geographic heatmap: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics/real-time")
async def get_real_time_statistics(
    current_user: User = Depends(get_current_user)
):
    """Get real-time statistics and counters"""
    try:
        stats = await dashboard_service.get_real_time_statistics(
            user_id=current_user.id
        )
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting real-time statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/alerts/mark-read/{alert_id}")
async def mark_alert_read(
    alert_id: int,
    current_user: User = Depends(get_current_user)
):
    """Mark an alert as read"""
    try:
        success = await dashboard_service.mark_alert_read(
            alert_id=alert_id,
            user_id=current_user.id
        )
        
        if not success:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return {"message": "Alert marked as read"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking alert as read: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/widgets/custom")
async def get_custom_widgets(
    current_user: User = Depends(get_current_user)
):
    """Get custom dashboard widgets configuration"""
    try:
        widgets = await dashboard_service.get_custom_widgets(
            user_id=current_user.id
        )
        
        return widgets
        
    except Exception as e:
        logger.error(f"Error getting custom widgets: {e}")
        raise HTTPException(status_code=500, detail=str(e))

