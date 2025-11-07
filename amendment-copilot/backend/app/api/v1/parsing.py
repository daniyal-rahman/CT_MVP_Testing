# Purpose: API endpoint to trigger parsing
# Pattern: Async processing (for MVP, can be synchronous)

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from ...database import get_db
from ...services.parsing_service import ParsingService

router = APIRouter()

@router.post("/{amendment_id}/parse", response_model=dict)
async def parse_amendment(
    amendment_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Trigger parsing of an amendment
    
    This will:
    1. Extract text from the document
    2. Use LLM to identify changes
    3. Save changes to database
    
    For MVP, this is synchronous. In production, should be async job.
    """
    parsing_service = ParsingService(db)
    
    try:
        # For MVP: synchronous parsing
        # For production: background_tasks.add_task(parsing_service.parse_amendment, amendment_id)
        
        result = parsing_service.parse_amendment(amendment_id)
        
        return {
            "status": "completed",
            "amendment_id": amendment_id,
            "change_count": result["change_count"],
            "message": f"Successfully extracted {result['change_count']} changes"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Parsing failed: {str(e)}"
        )

@router.get("/{amendment_id}/changes")
async def get_changes(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get all extracted changes for an amendment"""
    from ...models.protocol_change import ProtocolChange
    import uuid
    
    try:
        amendment_uuid = uuid.UUID(amendment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amendment ID format")
    
    changes = db.query(ProtocolChange).filter(
        ProtocolChange.amendment_id == amendment_uuid
    ).all()
    
    return {
        "amendment_id": amendment_id,
        "change_count": len(changes),
        "changes": [
            {
                "id": str(change.id),
                "change_type": change.change_type.value,
                "severity": change.severity.value,
                "section_number": change.section_number,
                "section_title": change.section_title,
                "description": change.description,
                "old_text": change.old_text,
                "new_text": change.new_text,
                "structured_data": change.structured_data,
            }
            for change in changes
        ]
    }

