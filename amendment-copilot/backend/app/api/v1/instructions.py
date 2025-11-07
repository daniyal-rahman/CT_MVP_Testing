# Purpose: Instruction generation API endpoints

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid

from ...database import get_db
from ...services.instruction_service import InstructionService
from ...models.instruction import Instruction
from ...models.system_impact import SystemImpact

router = APIRouter()

@router.post("/{impact_id}/generate-instruction", response_model=dict)
async def generate_instruction(
    impact_id: str,
    db: Session = Depends(get_db)
):
    """
    Generate instruction for a specific system impact
    
    This will:
    1. Load the impact and related change/amendment
    2. Select appropriate template
    3. Generate instruction text
    4. Create Instruction record
    """
    instruction_service = InstructionService(db)
    
    try:
        result = instruction_service.generate_instructions(impact_id)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Instruction generation failed: {str(e)}"
        )

@router.post("/{amendment_id}/generate-all-instructions", response_model=dict)
async def generate_all_instructions(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """
    Generate instructions for all impacts of an amendment
    """
    instruction_service = InstructionService(db)
    
    try:
        result = instruction_service.generate_all_instructions(amendment_id)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Instruction generation failed: {str(e)}"
        )

@router.get("/{impact_id}/instructions")
async def get_instructions(
    impact_id: str,
    db: Session = Depends(get_db)
):
    """Get all instructions for an impact"""
    try:
        impact_uuid = uuid.UUID(impact_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid impact ID format")
    
    instructions = db.query(Instruction).filter(
        Instruction.impact_id == impact_uuid
    ).order_by(Instruction.order).all()
    
    return {
        "impact_id": impact_id,
        "instruction_count": len(instructions),
        "instructions": [
            {
                "id": str(instruction.id),
                "title": instruction.title,
                "instruction_text": instruction.instruction_text,
                "copy_paste_content": instruction.copy_paste_content,
                "order": instruction.order,
                "estimated_minutes": instruction.estimated_minutes,
                "status": instruction.status.value,
                "config_data": instruction.config_data,
                "validation_checklist": instruction.validation_checklist,
            }
            for instruction in instructions
        ]
    }

@router.get("/amendments/{amendment_id}/instructions")
async def get_amendment_instructions(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get all instructions for an amendment, grouped by system"""
    try:
        amendment_uuid = uuid.UUID(amendment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amendment ID format")
    
    # Get all impacts for the amendment
    impacts = db.query(SystemImpact).filter(
        SystemImpact.amendment_id == amendment_uuid
    ).all()
    
    # Get all instructions for these impacts
    impact_ids = [impact.id for impact in impacts]
    instructions = db.query(Instruction).filter(
        Instruction.impact_id.in_(impact_ids)
    ).order_by(Instruction.order).all()
    
    # Group by system
    by_system = {}
    for instruction in instructions:
        # Find the impact for this instruction
        impact = next((imp for imp in impacts if imp.id == instruction.impact_id), None)
        if not impact:
            continue
        
        system_key = impact.system_type.value
        if system_key not in by_system:
            by_system[system_key] = {
                "system_type": system_key,
                "system_name": impact.system_name,
                "instructions": []
            }
        
        by_system[system_key]["instructions"].append({
            "id": str(instruction.id),
            "title": instruction.title,
            "instruction_text": instruction.instruction_text,
            "copy_paste_content": instruction.copy_paste_content,
            "order": instruction.order,
            "estimated_minutes": instruction.estimated_minutes,
            "status": instruction.status.value,
            "config_data": instruction.config_data,
            "validation_checklist": instruction.validation_checklist,
            "impact_id": str(instruction.impact_id),
        })
    
    return {
        "amendment_id": amendment_id,
        "total_instructions": len(instructions),
        "by_system": list(by_system.values()),
        "instructions": [
            {
                "id": str(instruction.id),
                "title": instruction.title,
                "instruction_text": instruction.instruction_text,
                "copy_paste_content": instruction.copy_paste_content,
                "order": instruction.order,
                "estimated_minutes": instruction.estimated_minutes,
                "status": instruction.status.value,
                "config_data": instruction.config_data,
                "validation_checklist": instruction.validation_checklist,
                "impact_id": str(instruction.impact_id),
            }
            for instruction in instructions
        ]
    }

@router.get("/instructions/{instruction_id}")
async def get_instruction(
    instruction_id: str,
    db: Session = Depends(get_db)
):
    """Get a single instruction by ID"""
    try:
        instruction_uuid = uuid.UUID(instruction_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid instruction ID format")
    
    instruction = db.query(Instruction).filter(
        Instruction.id == instruction_uuid
    ).first()
    
    if not instruction:
        raise HTTPException(status_code=404, detail="Instruction not found")
    
    # Get the impact for context
    impact = db.query(SystemImpact).filter(
        SystemImpact.id == instruction.impact_id
    ).first()
    
    return {
        "id": str(instruction.id),
        "title": instruction.title,
        "instruction_text": instruction.instruction_text,
        "copy_paste_content": instruction.copy_paste_content,
        "order": instruction.order,
        "estimated_minutes": instruction.estimated_minutes,
        "status": instruction.status.value,
        "config_data": instruction.config_data,
        "validation_checklist": instruction.validation_checklist,
        "impact": {
            "id": str(impact.id) if impact else None,
            "system_name": impact.system_name if impact else None,
            "system_type": impact.system_type.value if impact else None,
        } if impact else None,
    }

@router.patch("/instructions/{instruction_id}/status")
async def update_instruction_status(
    instruction_id: str,
    status: str,
    db: Session = Depends(get_db)
):
    """Update instruction status"""
    try:
        instruction_uuid = uuid.UUID(instruction_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid instruction ID format")
    
    instruction = db.query(Instruction).filter(
        Instruction.id == instruction_uuid
    ).first()
    
    if not instruction:
        raise HTTPException(status_code=404, detail="Instruction not found")
    
    # Validate status
    from ...models.instruction import InstructionStatus
    try:
        new_status = InstructionStatus(status.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    instruction.status = new_status
    
    if new_status == InstructionStatus.COMPLETED:
        from datetime import datetime
        instruction.completed_at = datetime.now().isoformat()
    
    db.commit()
    
    return {
        "instruction_id": instruction_id,
        "status": instruction.status.value,
        "message": "Status updated successfully"
    }

