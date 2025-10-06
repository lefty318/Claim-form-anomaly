"""
File upload endpoints for medical claims data
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List
import pandas as pd
import os
import logging
from datetime import datetime
import uuid

from app.core.config import settings
from app.services.file_processor import FileProcessor
from app.services.anomaly_service import AnomalyDetectionService
from app.api.api_v1.deps import get_current_user
from app.db.models import User

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
file_processor = FileProcessor()
anomaly_service = AnomalyDetectionService()


@router.post("/claims/csv")
async def upload_claims_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """Upload CSV file with medical claims data"""
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="Only CSV files are allowed")
        
        # Validate file size
        if file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File size exceeds maximum allowed size")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"{file_id}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Save file
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process file in background
        if background_tasks:
            background_tasks.add_task(
                process_claims_file,
                file_path,
                file_id,
                current_user.id
            )
        
        return JSONResponse({
            "message": "File uploaded successfully",
            "file_id": file_id,
            "filename": filename,
            "status": "processing"
        })
        
    except Exception as e:
        logger.error(f"Error uploading CSV file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/claims/excel")
async def upload_claims_excel(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """Upload Excel file with medical claims data"""
    try:
        # Validate file type
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="Only Excel files are allowed")
        
        # Validate file size
        if file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File size exceeds maximum allowed size")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"{file_id}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Save file
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process file in background
        if background_tasks:
            background_tasks.add_task(
                process_claims_file,
                file_path,
                file_id,
                current_user.id
            )
        
        return JSONResponse({
            "message": "File uploaded successfully",
            "file_id": file_id,
            "filename": filename,
            "status": "processing"
        })
        
    except Exception as e:
        logger.error(f"Error uploading Excel file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/claims/documents")
async def upload_claim_documents(
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """Upload PDF or image files with claim documents"""
    try:
        # Validate file types
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
        for file in files:
            if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
                raise HTTPException(
                    status_code=400, 
                    detail=f"File {file.filename} has unsupported format. Allowed: {allowed_extensions}"
                )
            
            if file.size > settings.MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=400, 
                    detail=f"File {file.filename} exceeds maximum allowed size"
                )
        
        # Process each file
        file_ids = []
        for file in files:
            file_id = str(uuid.uuid4())
            filename = f"{file_id}_{file.filename}"
            file_path = os.path.join(settings.UPLOAD_DIR, filename)
            
            # Save file
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            file_ids.append(file_id)
            
            # Process file in background
            if background_tasks:
                background_tasks.add_task(
                    process_document_file,
                    file_path,
                    file_id,
                    current_user.id
                )
        
        return JSONResponse({
            "message": f"{len(files)} files uploaded successfully",
            "file_ids": file_ids,
            "status": "processing"
        })
        
    except Exception as e:
        logger.error(f"Error uploading document files: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{file_id}")
async def get_upload_status(
    file_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get processing status of uploaded file"""
    try:
        # This would typically check a database or cache for processing status
        # For now, return a simple status
        return JSONResponse({
            "file_id": file_id,
            "status": "completed",  # or "processing", "failed"
            "message": "File processing completed successfully"
        })
        
    except Exception as e:
        logger.error(f"Error getting upload status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def process_claims_file(file_path: str, file_id: str, user_id: int):
    """Background task to process uploaded claims file"""
    try:
        logger.info(f"Processing claims file: {file_path}")
        
        # Read file based on extension
        if file_path.endswith('.csv'):
            data = pd.read_csv(file_path)
        elif file_path.endswith(('.xlsx', '.xls')):
            data = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
        
        # Process data
        processed_data = file_processor.process_claims_data(data)
        
        # Run anomaly detection
        anomaly_results = await anomaly_service.detect_anomalies(processed_data)
        
        # Store results in database
        await anomaly_service.store_results(file_id, anomaly_results, user_id)
        
        logger.info(f"Successfully processed file: {file_path}")
        
    except Exception as e:
        logger.error(f"Error processing file {file_path}: {e}")
        # Store error status in database
        await anomaly_service.store_error(file_id, str(e), user_id)


async def process_document_file(file_path: str, file_id: str, user_id: int):
    """Background task to process uploaded document file"""
    try:
        logger.info(f"Processing document file: {file_path}")
        
        # Extract text from document
        extracted_text = file_processor.extract_text_from_document(file_path)
        
        # Process unstructured text
        processed_text = file_processor.process_unstructured_text(extracted_text)
        
        # Run NLP-based anomaly detection
        anomaly_results = await anomaly_service.detect_text_anomalies(processed_text)
        
        # Store results in database
        await anomaly_service.store_text_results(file_id, anomaly_results, user_id)
        
        logger.info(f"Successfully processed document: {file_path}")
        
    except Exception as e:
        logger.error(f"Error processing document {file_path}: {e}")
        # Store error status in database
        await anomaly_service.store_error(file_id, str(e), user_id)

