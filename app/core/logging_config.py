"""
Logging configuration for the Medical Claims Anomaly Detection System
"""

import logging
import logging.handlers
import os
from datetime import datetime
from app.core.config import settings


def setup_logging():
    """Setup application logging configuration"""
    
    # Create logs directory if it doesn't exist
    os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            # File handler with rotation
            logging.handlers.RotatingFileHandler(
                settings.LOG_FILE,
                maxBytes=10*1024*1024,  # 10MB
                backupCount=5
            ),
            # Console handler
            logging.StreamHandler()
        ]
    )
    
    # Configure specific loggers
    loggers = [
        'app',
        'uvicorn',
        'fastapi',
        'sqlalchemy.engine',
        'pymongo'
    ]
    
    for logger_name in loggers:
        logger = logging.getLogger(logger_name)
        logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # Security logger for HIPAA compliance
    security_logger = logging.getLogger('security')
    security_handler = logging.handlers.RotatingFileHandler(
        './logs/security.log',
        maxBytes=10*1024*1024,
        backupCount=10
    )
    security_handler.setFormatter(
        logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    )
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.INFO)
    
    # Audit logger for compliance tracking
    audit_logger = logging.getLogger('audit')
    audit_handler = logging.handlers.RotatingFileHandler(
        './logs/audit.log',
        maxBytes=10*1024*1024,
        backupCount=20
    )
    audit_handler.setFormatter(
        logging.Formatter('%(asctime)s - %(message)s')
    )
    audit_logger.addHandler(audit_handler)
    audit_logger.setLevel(logging.INFO)


def log_security_event(event_type: str, user_id: str, details: str):
    """Log security-related events for HIPAA compliance"""
    security_logger = logging.getLogger('security')
    security_logger.info(f"SECURITY_EVENT: {event_type} | User: {user_id} | Details: {details}")


def log_audit_event(action: str, user_id: str, resource: str, details: str = ""):
    """Log audit events for compliance tracking"""
    audit_logger = logging.getLogger('audit')
    timestamp = datetime.utcnow().isoformat()
    audit_logger.info(f"AUDIT: {timestamp} | User: {user_id} | Action: {action} | Resource: {resource} | Details: {details}")

