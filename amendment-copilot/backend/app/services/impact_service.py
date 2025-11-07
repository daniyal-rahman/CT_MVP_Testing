# Purpose: Impact mapping service
# CRITICAL: Map all changes to affected systems, create impact records

from sqlalchemy.orm import Session
from typing import Dict, Any, List
import logging
import uuid

from ..models.amendment import Amendment, AmendmentStatus
from ..models.protocol_change import ProtocolChange
from ..models.system_impact import SystemImpact, ImpactSeverity
from ..impact_mapping.system_mapper import SystemMapper

logger = logging.getLogger(__name__)

class ImpactService:
    """Service for mapping changes to system impacts"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze_impacts(self, amendment_id: str) -> Dict[str, Any]:
        """
        Analyze all changes for an amendment and create system impacts
        
        Steps:
        1. Load amendment and all its changes
        2. For each change, map to affected systems
        3. Create SystemImpact records
        4. Update amendment status
        
        Returns summary of impact analysis
        """
        try:
            # Load amendment
            amendment_uuid = uuid.UUID(amendment_id)
            amendment = self.db.query(Amendment).filter(
                Amendment.id == amendment_uuid
            ).first()
            
            if not amendment:
                raise ValueError(f"Amendment {amendment_id} not found")
            
            # Get all changes
            changes = self.db.query(ProtocolChange).filter(
                ProtocolChange.amendment_id == amendment_uuid
            ).all()
            
            if not changes:
                logger.warning(f"No changes found for amendment {amendment_id}")
                return {
                    "amendment_id": amendment_id,
                    "status": "no_changes",
                    "impact_count": 0,
                    "message": "No changes to analyze"
                }
            
            # Map each change to impacts
            total_impacts = 0
            for change in changes:
                impacts = SystemMapper.map_change_to_impacts(change)
                
                for impact_data in impacts:
                    # Create SystemImpact record
                    system_impact = SystemImpact(
                        amendment_id=amendment_uuid,
                        change_id=change.id,
                        system_type=impact_data["system_type"],
                        system_name=impact_data["system_name"],
                        severity=ImpactSeverity(impact_data["severity"]),
                        description=impact_data["description"],
                        estimated_hours=impact_data["estimated_hours"],
                        instruction_count=0
                    )
                    
                    self.db.add(system_impact)
                    total_impacts += 1
            
            # Update amendment status
            amendment.status = AmendmentStatus.ANALYSIS_COMPLETE
            self.db.commit()
            
            logger.info(f"Created {total_impacts} system impacts for amendment {amendment_id}")
            
            return {
                "amendment_id": amendment_id,
                "status": "success",
                "impact_count": total_impacts,
                "change_count": len(changes),
                "message": f"Analyzed {len(changes)} changes, created {total_impacts} system impacts"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing impacts for amendment {amendment_id}: {e}")
            self.db.rollback()
            raise RuntimeError(f"Failed to analyze impacts: {e}")

