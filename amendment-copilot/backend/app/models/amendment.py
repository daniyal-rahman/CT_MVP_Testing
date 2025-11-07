# Purpose: Amendment document tracking
# This is the root entity - everything else references this

from sqlalchemy import Column, String, Integer, Text, Enum
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum

class AmendmentStatus(enum.Enum):
    UPLOADED = "uploaded"
    PARSING = "parsing"
    PARSED = "parsed"
    ANALYSIS_COMPLETE = "analysis_complete"
    ERROR = "error"

class Amendment(BaseModel):
    __tablename__ = "amendments"
    
    # File metadata
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    file_type = Column(String(50), nullable=False)  # "pdf" or "docx"
    
    # Protocol identification
    protocol_number = Column(String(100))  # Extracted or user-provided
    protocol_version_old = Column(String(50))  # e.g., "v1.0"
    protocol_version_new = Column(String(50))  # e.g., "v2.0"
    
    # Processing status
    status = Column(Enum(AmendmentStatus), default=AmendmentStatus.UPLOADED)
    
    # Extracted text (for reference)
    raw_text = Column(Text)  # Full extracted text
    
    # Relationships
    changes = relationship("ProtocolChange", back_populates="amendment", cascade="all, delete-orphan")
    impacts = relationship("SystemImpact", back_populates="amendment", cascade="all, delete-orphan")


