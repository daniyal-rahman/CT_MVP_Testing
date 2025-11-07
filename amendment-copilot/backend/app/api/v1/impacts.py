# Purpose: Impact analysis API endpoints

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid

from ...database import get_db
from ...services.impact_service import ImpactService
from ...models.system_impact import SystemImpact

router = APIRouter()

@router.post("/{amendment_id}/analyze-impacts", response_model=dict)
async def analyze_impacts(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """
    Analyze amendment changes and create system impacts
    
    This will:
    1. Load all changes for the amendment
    2. Map each change to affected systems
    3. Create SystemImpact records
    4. Update amendment status to ANALYSIS_COMPLETE
    """
    impact_service = ImpactService(db)
    
    try:
        result = impact_service.analyze_impacts(amendment_id)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Impact analysis failed: {str(e)}"
        )

@router.get("/{amendment_id}/impacts")
async def get_impacts(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get all system impacts for an amendment"""
    try:
        amendment_uuid = uuid.UUID(amendment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amendment ID format")
    
    impacts = db.query(SystemImpact).filter(
        SystemImpact.amendment_id == amendment_uuid
    ).all()
    
    # Group by system type
    by_system = {}
    for impact in impacts:
        system_key = impact.system_type.value
        if system_key not in by_system:
            by_system[system_key] = []
        
        by_system[system_key].append({
            "id": str(impact.id),
            "system_type": impact.system_type.value,
            "system_name": impact.system_name,
            "severity": impact.severity.value,
            "description": impact.description,
            "estimated_hours": impact.estimated_hours,
            "instruction_count": impact.instruction_count,
            "change_id": str(impact.change_id),
        })
    
    return {
        "amendment_id": amendment_id,
        "total_impacts": len(impacts),
        "by_system": by_system,
        "impacts": [
            {
                "id": str(impact.id),
                "system_type": impact.system_type.value,
                "system_name": impact.system_name,
                "severity": impact.severity.value,
                "description": impact.description,
                "estimated_hours": impact.estimated_hours,
                "instruction_count": impact.instruction_count,
                "change_id": str(impact.change_id),
            }
            for impact in impacts
        ]
    }

@router.get("/{amendment_id}/impacts/summary")
async def get_impacts_summary(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get summary of impacts grouped by system"""
    try:
        amendment_uuid = uuid.UUID(amendment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amendment ID format")
    
    impacts = db.query(SystemImpact).filter(
        SystemImpact.amendment_id == amendment_uuid
    ).all()
    
    # Group by system_type
    by_system = {}
    total_hours = 0
    severity_breakdown = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
    }
    
    for impact in impacts:
        system_key = impact.system_type.value
        if system_key not in by_system:
            by_system[system_key] = {
                "system_type": system_key,
                "system_name": impact.system_name,
                "count": 0,
                "total_hours": 0,
                "severity_breakdown": {
                    "critical": 0,
                    "high": 0,
                    "medium": 0,
                    "low": 0,
                }
            }
        
        by_system[system_key]["count"] += 1
        by_system[system_key]["total_hours"] += impact.estimated_hours or 0
        by_system[system_key]["severity_breakdown"][impact.severity.value] += 1
        
        total_hours += impact.estimated_hours or 0
        severity_breakdown[impact.severity.value] += 1
    
    # Calculate unique systems count
    systems_affected = len(by_system)
    
    return {
        "amendment_id": amendment_id,
        "total_impacts": len(impacts),
        "systems_affected": systems_affected,
        "total_hours": total_hours,
        "total_business_days": round(total_hours / 8, 1),
        "severity_breakdown": severity_breakdown,
        "by_system": list(by_system.values()),
    }

