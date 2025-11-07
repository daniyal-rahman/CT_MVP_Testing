# Purpose: Specific actionable instructions for each impact
# The "copy-pasteable" content users need

from sqlalchemy import Column, String, Text, Enum, ForeignKey, Integer, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .base import BaseModel
import enum

class InstructionStatus(enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"

class Instruction(BaseModel):
    __tablename__ = "instructions"
    
    impact_id = Column(UUID(as_uuid=True), ForeignKey("system_impacts.id"), nullable=False)
    
    # Instruction metadata
    title = Column(String(255), nullable=False)
    order = Column(Integer, default=0)  # Display order
    estimated_minutes = Column(Integer)
    
    # Content
    instruction_text = Column(Text, nullable=False)  # Markdown formatted
    copy_paste_content = Column(Text)  # The actual copy-pasteable part
    
    # Configuration data (for templates)
    config_data = Column(JSONB)  # Field configs, API calls, etc.
    
    # Validation
    validation_checklist = Column(JSONB)  # List of validation steps
    
    # Status
    status = Column(Enum(InstructionStatus), default=InstructionStatus.PENDING)
    completed_at = Column(String(50))  # Timestamp when marked complete
    
    # Relationships
    impact = relationship("SystemImpact", back_populates="instructions")


