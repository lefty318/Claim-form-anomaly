#!/usr/bin/env python3
"""
Database initialization script for Medical Claims Anomaly Detection System
"""

import os
import sys
import asyncio
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.core.config import settings
from app.db.database import Base, init_db
from app.db.models import User
from app.core.security import get_password_hash

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect to PostgreSQL server (not specific database)
        engine = create_engine(
            f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/postgres"
        )
        
        with engine.connect() as conn:
            # Check if database exists
            result = conn.execute(
                text(f"SELECT 1 FROM pg_database WHERE datname = '{settings.POSTGRES_DB}'")
            )
            
            if not result.fetchone():
                # Create database
                conn.execute(text(f"CREATE DATABASE {settings.POSTGRES_DB}"))
                print(f"Database '{settings.POSTGRES_DB}' created successfully")
            else:
                print(f"Database '{settings.POSTGRES_DB}' already exists")
                
    except Exception as e:
        print(f"Error creating database: {e}")
        raise

def create_tables():
    """Create all database tables"""
    try:
        # Create engine for the specific database
        engine = create_engine(settings.DATABASE_URL)
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
        
    except Exception as e:
        print(f"Error creating tables: {e}")
        raise

def create_admin_user():
    """Create default admin user"""
    try:
        engine = create_engine(settings.DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        db = SessionLocal()
        
        # Check if admin user already exists
        existing_admin = db.query(User).filter(User.username == "admin").first()
        
        if not existing_admin:
            # Create admin user
            admin_user = User(
                username="admin",
                email="admin@medicalclaims.com",
                full_name="System Administrator",
                hashed_password=get_password_hash("admin123"),
                is_active=True,
                is_admin=True
            )
            
            db.add(admin_user)
            db.commit()
            print("Admin user created successfully")
            print("Username: admin")
            print("Password: admin123")
            print("Please change the password after first login!")
        else:
            print("Admin user already exists")
            
        db.close()
        
    except Exception as e:
        print(f"Error creating admin user: {e}")
        raise

def main():
    """Main initialization function"""
    print("Initializing Medical Claims Anomaly Detection System Database...")
    
    try:
        # Create database
        create_database()
        
        # Create tables
        create_tables()
        
        # Create admin user
        create_admin_user()
        
        print("Database initialization completed successfully!")
        
    except Exception as e:
        print(f"Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

