"""
User service for authentication and user management
"""

from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import logging

from app.db.models import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password

logger = logging.getLogger(__name__)


class UserService:
    """Service for user management operations"""
    
    def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()
    
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()
    
    def create_user(self, db: Session, user_data: UserCreate) -> User:
        """Create a new user"""
        try:
            # Hash password
            hashed_password = get_password_hash(user_data.password)
            
            # Create user object
            db_user = User(
                username=user_data.username,
                email=user_data.email,
                full_name=user_data.full_name,
                hashed_password=hashed_password,
                is_active=True,
                is_admin=False
            )
            
            # Add to database
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            
            logger.info(f"User created: {db_user.username}")
            return db_user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating user: {e}")
            raise
    
    def update_user_profile(
        self, 
        db: Session, 
        user_id: int, 
        full_name: Optional[str] = None,
        email: Optional[str] = None
    ) -> Optional[User]:
        """Update user profile"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return None
            
            # Update fields if provided
            if full_name is not None:
                user.full_name = full_name
            if email is not None:
                # Check if email is already taken
                existing_user = self.get_user_by_email(db, email)
                if existing_user and existing_user.id != user_id:
                    raise ValueError("Email already taken")
                user.email = email
            
            user.updated_at = datetime.utcnow()
            
            db.commit()
            db.refresh(user)
            
            logger.info(f"User profile updated: {user.username}")
            return user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating user profile: {e}")
            raise
    
    def change_password(self, db: Session, user_id: int, new_password: str) -> bool:
        """Change user password"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return False
            
            # Hash new password
            hashed_password = get_password_hash(new_password)
            user.hashed_password = hashed_password
            user.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"Password changed for user: {user.username}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error changing password: {e}")
            raise
    
    def authenticate_user(self, db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate user with username and password"""
        try:
            user = self.get_user_by_username(db, username)
            if not user:
                return None
            
            if not verify_password(password, user.hashed_password):
                return None
            
            return user
            
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None
    
    def deactivate_user(self, db: Session, user_id: int) -> bool:
        """Deactivate a user account"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return False
            
            user.is_active = False
            user.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"User deactivated: {user.username}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deactivating user: {e}")
            raise
    
    def activate_user(self, db: Session, user_id: int) -> bool:
        """Activate a user account"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return False
            
            user.is_active = True
            user.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"User activated: {user.username}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error activating user: {e}")
            raise
    
    def make_admin(self, db: Session, user_id: int) -> bool:
        """Make a user an admin"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return False
            
            user.is_admin = True
            user.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"User made admin: {user.username}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error making user admin: {e}")
            raise
    
    def remove_admin(self, db: Session, user_id: int) -> bool:
        """Remove admin privileges from a user"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return False
            
            user.is_admin = False
            user.updated_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"Admin privileges removed from user: {user.username}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error removing admin privileges: {e}")
            raise
    
    def get_user_stats(self, db: Session, user_id: int) -> dict:
        """Get user statistics"""
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return {}
            
            # This would typically include more statistics
            # For now, return basic info
            return {
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "is_active": user.is_active,
                "is_admin": user.is_admin,
                "created_at": user.created_at,
                "last_login": user.updated_at
            }
            
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return {}

