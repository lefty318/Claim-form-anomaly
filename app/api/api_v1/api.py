"""
API v1 router configuration
"""

from fastapi import APIRouter
from app.api.api_v1.endpoints import (
    auth,
    claims,
    anomaly_detection,
    reports,
    upload,
    dashboard
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(claims.router, prefix="/claims", tags=["claims"])
api_router.include_router(anomaly_detection.router, prefix="/anomaly", tags=["anomaly-detection"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(upload.router, prefix="/upload", tags=["file-upload"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])

