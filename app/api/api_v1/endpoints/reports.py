"""
Reports and analytics endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, Query, Response
from fastapi.responses import FileResponse
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import os
import tempfile

from app.services.reports_service import ReportsService
from app.api.api_v1.deps import get_current_user
from app.db.models import User
from app.schemas.reports import ReportRequest, ReportResponse

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
reports_service = ReportsService()


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    report_request: ReportRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate a comprehensive anomaly detection report"""
    try:
        report = await reports_service.generate_anomaly_report(
            user_id=current_user.id,
            report_type=report_request.report_type,
            start_date=report_request.start_date,
            end_date=report_request.end_date,
            filters=report_request.filters
        )
        
        logger.info(f"Report generated for user {current_user.id}: {report['report_id']}")
        
        return ReportResponse(
            report_id=report['report_id'],
            report_type=report['report_type'],
            status=report['status'],
            created_at=report['created_at'],
            file_path=report.get('file_path'),
            summary=report.get('summary')
        )
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{report_id}")
async def download_report(
    report_id: str,
    format: str = Query("pdf", regex="^(pdf|excel|csv)$"),
    current_user: User = Depends(get_current_user)
):
    """Download a generated report in specified format"""
    try:
        file_path = await reports_service.download_report(
            report_id=report_id,
            format=format,
            user_id=current_user.id
        )
        
        if not file_path or not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Report file not found")
        
        # Determine media type
        media_types = {
            "pdf": "application/pdf",
            "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "csv": "text/csv"
        }
        
        return FileResponse(
            path=file_path,
            media_type=media_types.get(format, "application/octet-stream"),
            filename=f"anomaly_report_{report_id}.{format}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading report {report_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_reports(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    report_type: Optional[str] = None
):
    """List all reports for the current user"""
    try:
        reports = await reports_service.list_reports(
            user_id=current_user.id,
            skip=skip,
            limit=limit,
            report_type=report_type
        )
        
        return reports
        
    except Exception as e:
        logger.error(f"Error listing reports: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{report_id}")
async def get_report_details(
    report_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get detailed information about a specific report"""
    try:
        report = await reports_service.get_report_details(
            report_id=report_id,
            user_id=current_user.id
        )
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return report
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting report details {report_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{report_id}")
async def delete_report(
    report_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete a report"""
    try:
        success = await reports_service.delete_report(
            report_id=report_id,
            user_id=current_user.id
        )
        
        if not success:
            raise HTTPException(status_code=404, detail="Report not found")
        
        logger.info(f"Report deleted: {report_id} by user {current_user.id}")
        
        return {"message": "Report deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting report {report_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/dashboard")
async def get_dashboard_analytics(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get analytics data for dashboard"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        analytics = await reports_service.get_dashboard_analytics(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting dashboard analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/trends")
async def get_anomaly_trends(
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=7, le=365),
    granularity: str = Query("daily", regex="^(daily|weekly|monthly)$")
):
    """Get anomaly detection trends over time"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        trends = await reports_service.get_anomaly_trends(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date,
            granularity=granularity
        )
        
        return trends
        
    except Exception as e:
        logger.error(f"Error getting anomaly trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/providers")
async def get_provider_analytics(
    current_user: User = Depends(get_current_user),
    limit: int = Query(20, ge=1, le=100)
):
    """Get provider risk analytics"""
    try:
        analytics = await reports_service.get_provider_analytics(
            user_id=current_user.id,
            limit=limit
        )
        
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting provider analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/geographic")
async def get_geographic_analytics(
    current_user: User = Depends(get_current_user)
):
    """Get geographic distribution of anomalies"""
    try:
        analytics = await reports_service.get_geographic_analytics(
            user_id=current_user.id
        )
        
        return analytics
        
    except Exception as e:
        logger.error(f"Error getting geographic analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/anomalies")
async def export_anomalies(
    current_user: User = Depends(get_current_user),
    format: str = Query("csv", regex="^(csv|excel)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    filters: Optional[Dict[str, Any]] = None
):
    """Export anomaly data in specified format"""
    try:
        if not start_date:
            start_date = datetime.now() - timedelta(days=30)
        if not end_date:
            end_date = datetime.now()
        
        file_path = await reports_service.export_anomalies(
            user_id=current_user.id,
            format=format,
            start_date=start_date,
            end_date=end_date,
            filters=filters or {}
        )
        
        if not file_path or not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Export file not found")
        
        # Determine media type
        media_types = {
            "csv": "text/csv",
            "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        }
        
        return FileResponse(
            path=file_path,
            media_type=media_types.get(format, "application/octet-stream"),
            filename=f"anomalies_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting anomalies: {e}")
        raise HTTPException(status_code=500, detail=str(e))

