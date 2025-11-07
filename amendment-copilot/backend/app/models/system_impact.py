# Purpose: Map changes to affected systems
# Links ProtocolChange to specific system updates needed

from sqlalchemy import Column, String, Text, Enum, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .base import BaseModel
import enum

class SystemType(enum.Enum):
    EDC = "edc"
    IRT = "irt"
    ETMF = "etmf"
    TRAINING = "training"
    ECONSENT = "econsent"
    ECOA = "ecoa"
    LMS = "lms"
    CTMS = "ctms"

class ImpactSeverity(enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class SystemImpact(BaseModel):
    __tablename__ = "system_impacts"
    
    amendment_id = Column(UUID(as_uuid=True), ForeignKey("amendments.id"), nullable=False)
    change_id = Column(UUID(as_uuid=True), ForeignKey("protocol_changes.id"), nullable=False)
    
    # System identification
    system_type = Column(Enum(SystemType), nullable=False)
    system_name = Column(String(100))  # e.g., "Medidata Rave", "Veeva Vault"
    
    # Impact details
    severity = Column(Enum(ImpactSeverity), nullable=False)
    description = Column(Text)  # What needs to change
    estimated_hours = Column(Integer)  # Time estimate
    
    # Instructions
    instruction_count = Column(Integer, default=0)
    
    # Relationships
    amendment = relationship("Amendment", back_populates="impacts")
    change = relationship("ProtocolChange", back_populates="impacts")
    instructions = relationship("Instruction", back_populates="impact")


