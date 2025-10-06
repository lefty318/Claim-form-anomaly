"""
Database configuration and connection management
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# PostgreSQL Database
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=settings.LOG_LEVEL == "DEBUG"
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# MongoDB Database
mongo_client = MongoClient(settings.MONGODB_URL)
mongo_db = mongo_client[settings.MONGODB_DB]

# Async MongoDB for better performance
async_mongo_client = AsyncIOMotorClient(settings.MONGODB_URL)
async_mongo_db = async_mongo_client[settings.MONGODB_DB]


def get_db():
    """Get PostgreSQL database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_mongo_db():
    """Get MongoDB database instance"""
    return mongo_db


def get_async_mongo_db():
    """Get async MongoDB database instance"""
    return async_mongo_db


async def init_db():
    """Initialize database tables and indexes"""
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        # Create MongoDB indexes
        await create_mongo_indexes()
        
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


async def create_mongo_indexes():
    """Create MongoDB indexes for better performance"""
    try:
        # Medical notes collection indexes
        medical_notes = async_mongo_db.medical_notes
        await medical_notes.create_index("claim_id")
        await medical_notes.create_index("patient_id")
        await medical_notes.create_index("created_at")
        
        # Audit logs collection indexes
        audit_logs = async_mongo_db.audit_logs
        await audit_logs.create_index("user_id")
        await audit_logs.create_index("action")
        await audit_logs.create_index("timestamp")
        
        logger.info("MongoDB indexes created successfully")
    except Exception as e:
        logger.error(f"Failed to create MongoDB indexes: {e}")
        raise

