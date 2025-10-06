"""
Dependency injection for API endpoints
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Generator

from app.db.database import get_db
from app.core.security import get_current_user, get_current_active_user, get_current_admin_user
from app.db.models import User

# Re-export commonly used dependencies
get_db_session = get_db
get_current_user = get_current_user
get_current_active_user = get_current_active_user
get_current_admin_user = get_current_admin_user

