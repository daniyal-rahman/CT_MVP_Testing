# Purpose: Amendment upload and CRUD endpoints
# CRITICAL: Proper error handling, transaction management

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from ...database import get_db
from ...models.amendment import Amendment, AmendmentStatus
from ...schemas.amendment import AmendmentResponse, AmendmentList
from ...services.file_service import FileService

router = APIRouter()
file_service = FileService()

@router.post("/upload", response_model=AmendmentResponse)
async def upload_amendment(
    file: UploadFile = File(...),
    protocol_number: Optional[str] = Form(None),
    protocol_version_old: Optional[str] = Form(None),
    protocol_version_new: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload an amendment file
    
    Args:
        file: PDF or DOCX file
        protocol_number: Optional protocol identifier
        protocol_version_old: Old version (e.g., "v1.0")
        protocol_version_new: New version (e.g., "v2.0")
    """
    try:
        # Generate amendment ID
        amendment_id = uuid.uuid4()
        
        # Save file
        file_path, file_size = await file_service.save_file(file, str(amendment_id))
        
        # Determine file type
        file_type = "pdf" if file.filename and file.filename.endswith(".pdf") else "docx"
        
        # Create database record
        amendment = Amendment(
            id=amendment_id,
            filename=file.filename or "unknown",
            file_path=file_path,
            file_size_bytes=file_size,
            file_type=file_type,
            protocol_number=protocol_number,
            protocol_version_old=protocol_version_old,
            protocol_version_new=protocol_version_new,
            status=AmendmentStatus.UPLOADED
        )
        
        db.add(amendment)
        db.commit()
        db.refresh(amendment)
        
        # Convert to response model
        return AmendmentResponse.from_orm(amendment)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        # Clean up file if DB insert fails
        if 'file_path' in locals():
            file_service.delete_file(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=AmendmentList)
async def list_amendments(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all amendments"""
    amendments = db.query(Amendment).offset(skip).limit(limit).all()
    total = db.query(Amendment).count()
    
    return {
        "amendments": [AmendmentResponse.from_orm(a) for a in amendments],
        "total": total
    }

@router.get("/{amendment_id}", response_model=AmendmentResponse)
async def get_amendment(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get single amendment by ID"""
    try:
        amendment_uuid = uuid.UUID(amendment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amendment ID format")
    
    amendment = db.query(Amendment).filter(Amendment.id == amendment_uuid).first()
    
    if not amendment:
        raise HTTPException(status_code=404, detail="Amendment not found")
    
    return AmendmentResponse.from_orm(amendment)

@router.delete("/{amendment_id}")
async def delete_amendment(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Delete amendment and associated file"""
    try:
        amendment_uuid = uuid.UUID(amendment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amendment ID format")
    
    amendment = db.query(Amendment).filter(Amendment.id == amendment_uuid).first()
    
    if not amendment:
        raise HTTPException(status_code=404, detail="Amendment not found")
    
    # Delete file
    file_service.delete_file(amendment.file_path)
    
    # Delete database record (cascade will delete related records)
    db.delete(amendment)
    db.commit()
    
    return {"status": "deleted", "id": amendment_id}

