# Purpose: Individual changes extracted from amendment
# Each amendment has multiple changes

from sqlalchemy import Column, String, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .base import BaseModel
import enum

class ChangeType(enum.Enum):
    INCLUSION_CRITERIA = "inclusion_criteria"
    EXCLUSION_CRITERIA = "exclusion_criteria"
    VISIT_SCHEDULE = "visit_schedule"
    ENDPOINT = "endpoint"
    DOSING = "dosing"
    LAB_ASSESSMENT = "lab_assessment"
    SAFETY_MONITORING = "safety_monitoring"
    OTHER = "other"

class ChangeSeverity(enum.Enum):
    CRITICAL = "critical"      # Affects eligibility, primary endpoint
    MODERATE = "moderate"      # Affects procedures, secondary endpoints
    MINOR = "minor"           # Clarifications, administrative

class ProtocolChange(BaseModel):
    __tablename__ = "protocol_changes"
    
    amendment_id = Column(UUID(as_uuid=True), ForeignKey("amendments.id"), nullable=False)
    
    # Change classification
    change_type = Column(Enum(ChangeType), nullable=False)
    severity = Column(Enum(ChangeSeverity), nullable=False)
    
    # Change content
    section_number = Column(String(50))  # e.g., "5.2.1"
    section_title = Column(String(255))  # e.g., "Inclusion Criteria"
    old_text = Column(Text)
    new_text = Column(Text)
    description = Column(Text)  # Human-readable summary
    
    # Structured data (JSON)
    structured_data = Column(JSONB)  # Parsed parameters
    
    # Relationships
    amendment = relationship("Amendment", back_populates="changes")
    impacts = relationship("SystemImpact", back_populates="change")


