# Purpose: Handle file storage and validation
# CRITICAL: Validate file types, sizes, handle errors

import os
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException
from ..config import settings

class FileService:
    """Handles file upload and storage"""
    
    ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}
    
    def __init__(self):
        # Create upload directory if doesn't exist
        Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, file: UploadFile) -> None:
        """Validate file type and size"""
        # Check extension
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required"
            )
        
        ext = Path(file.filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {self.ALLOWED_EXTENSIONS}"
            )
        
        # Check size (will check after reading)
        # Note: file.size may not be available, so we check after reading
    
    async def save_file(self, file: UploadFile, amendment_id: str) -> tuple[str, int]:
        """
        Save uploaded file to disk
        Returns: (file_path, file_size_bytes)
        """
        self.validate_file(file)
        
        # Generate safe filename: {amendment_id}_{original_name}
        safe_filename = f"{amendment_id}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
        
        # Save file
        file_size = 0
        with open(file_path, "wb") as buffer:
            content = await file.read()
            file_size = len(content)
            
            # Check size after reading
            max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
            if file_size > max_bytes:
                os.remove(file_path)
                raise HTTPException(
                    status_code=400,
                    detail=f"File too large. Max: {settings.MAX_FILE_SIZE_MB}MB"
                )
            
            buffer.write(content)
        
        return file_path, file_size
    
    def delete_file(self, file_path: str) -> None:
        """Delete file from disk"""
        if os.path.exists(file_path):
            os.remove(file_path)


