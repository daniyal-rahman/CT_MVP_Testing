# Purpose: Pydantic schemas for API request/response
# CRITICAL: Use snake_case for all fields (matches DB)

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from ..models.amendment import AmendmentStatus

class AmendmentCreate(BaseModel):
    protocol_number: Optional[str] = None
    protocol_version_old: Optional[str] = None
    protocol_version_new: Optional[str] = None

class AmendmentResponse(BaseModel):
    id: str
    filename: str
    file_size_bytes: int
    file_type: str
    protocol_number: Optional[str]
    status: AmendmentStatus
    created_at: datetime
    
    @classmethod
    def from_orm(cls, obj):
        """Convert ORM model to response, handling UUID conversion"""
        data = {
            "id": str(obj.id),
            "filename": obj.filename,
            "file_size_bytes": obj.file_size_bytes,
            "file_type": obj.file_type,
            "protocol_number": obj.protocol_number,
            "status": obj.status,
            "created_at": obj.created_at,
        }
        return cls(**data)
    
    class Config:
        from_attributes = True  # Allows ORM model conversion

class AmendmentList(BaseModel):
    amendments: list[AmendmentResponse]
    total: int

