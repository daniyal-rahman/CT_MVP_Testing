# Purpose: Main parsing orchestration service
# CRITICAL: Transaction management, error handling, state updates

from sqlalchemy.orm import Session
from typing import Dict, Any, List
import logging

from ..models.amendment import Amendment, AmendmentStatus
from ..models.protocol_change import ProtocolChange, ChangeType, ChangeSeverity
from ..parsers import get_parser, TextCleaner
from ..llm.providers import get_llm_provider
from ..llm.prompts import SYSTEM_PROMPT, EXTRACT_CHANGES_PROMPT, PROTOCOL_METADATA_PROMPT
from ..llm.parsers import LLMResponseParser

logger = logging.getLogger(__name__)

class ParsingService:
    """Service for parsing amendment documents"""
    
    def __init__(self, db: Session):
        self.db = db
        self.llm_provider = get_llm_provider()
        self.response_parser = LLMResponseParser()
    
    def parse_amendment(self, amendment_id: str) -> Dict[str, Any]:
        """
        Parse an amendment document
        
        Steps:
        1. Load amendment from DB
        2. Extract text from file
        3. Clean text
        4. Extract changes with LLM
        5. Save changes to DB
        6. Update amendment status
        
        Returns summary of parsing results
        """
        amendment = None
        try:
            # Load amendment
            amendment_uuid = None
            try:
                import uuid
                amendment_uuid = uuid.UUID(amendment_id)
            except ValueError:
                raise ValueError(f"Invalid amendment ID format: {amendment_id}")
            
            amendment = self.db.query(Amendment).filter(
                Amendment.id == amendment_uuid
            ).first()
            
            if not amendment:
                raise ValueError(f"Amendment {amendment_id} not found")
            
            # Update status to parsing
            amendment.status = AmendmentStatus.PARSING
            self.db.commit()
            
            logger.info(f"Starting parse for amendment {amendment_id}")
            
            # Step 1: Extract text
            parser = get_parser(amendment.file_type)
            raw_text = parser.extract_text(amendment.file_path)
            
            # Step 2: Clean text
            cleaned_text = TextCleaner.clean(raw_text)
            
            # Save raw text to amendment
            amendment.raw_text = cleaned_text
            self.db.commit()
            
            # Step 3: Extract protocol metadata (optional)
            metadata = self._extract_metadata(cleaned_text)
            if metadata:
                if not amendment.protocol_number and metadata.get("protocol_number"):
                    amendment.protocol_number = metadata["protocol_number"]
                if not amendment.protocol_version_old and metadata.get("old_version"):
                    amendment.protocol_version_old = metadata["old_version"]
                if not amendment.protocol_version_new and metadata.get("new_version"):
                    amendment.protocol_version_new = metadata["new_version"]
                self.db.commit()
            
            # Step 4: Extract changes with LLM
            changes = self._extract_changes(cleaned_text)
            
            # Step 5: Save changes to database
            change_count = self._save_changes(str(amendment.id), changes)
            
            # Step 6: Update status
            amendment.status = AmendmentStatus.PARSED
            self.db.commit()
            
            logger.info(f"Successfully parsed amendment {amendment_id}: {change_count} changes")
            
            return {
                "amendment_id": amendment_id,
                "status": "success",
                "change_count": change_count,
                "text_length": len(cleaned_text),
            }
            
        except Exception as e:
            logger.error(f"Error parsing amendment {amendment_id}: {e}")
            
            # Update status to error
            if amendment:
                amendment.status = AmendmentStatus.ERROR
                self.db.commit()
            
            raise RuntimeError(f"Failed to parse amendment: {e}")
    
    def _extract_metadata(self, text: str) -> Dict[str, Any]:
        """Extract protocol metadata using LLM"""
        try:
            # Truncate text if too long (use first 5000 chars)
            text_sample = text[:5000]
            
            prompt = PROTOCOL_METADATA_PROMPT.format(amendment_text=text_sample)
            
            response = self.llm_provider.complete(
                prompt=prompt,
                system_prompt=SYSTEM_PROMPT,
                temperature=0.0,
                max_tokens=500,
                reasoning_effort="low",  # Use low for metadata extraction
                verbosity="low"
            )
            
            metadata = self.response_parser.parse_json_response(response)
            return metadata
            
        except Exception as e:
            logger.warning(f"Failed to extract metadata: {e}")
            return {}
    
    def _extract_changes(self, text: str) -> List[Dict[str, Any]]:
        """Extract changes using LLM"""
        # For very long documents, may need to chunk
        # For MVP, try with full text (up to ~15k tokens)
        max_chars = 60000  # Roughly 15k tokens
        if len(text) > max_chars:
            logger.warning(f"Text too long ({len(text)} chars), truncating to {max_chars}")
            text = text[:max_chars] + "\n\n[Document truncated...]"
        
        prompt = EXTRACT_CHANGES_PROMPT.format(amendment_text=text)
        
        response = self.llm_provider.complete(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
            temperature=0.0,
            max_tokens=4000,
            reasoning_effort="medium",  # Use medium for change extraction
            verbosity="medium"
        )
        
        # Parse response
        parsed = self.response_parser.parse_json_response(response)
        
        # Validate and clean changes
        changes = self.response_parser.validate_changes(
            parsed.get("changes", [])
        )
        
        return changes
    
    def _save_changes(self, amendment_id: str, changes: List[Dict]) -> int:
        """Save extracted changes to database"""
        import uuid
        amendment_uuid = uuid.UUID(amendment_id)
        saved_count = 0
        
        for change_data in changes:
            try:
                change = ProtocolChange(
                    amendment_id=amendment_uuid,
                    change_type=ChangeType(change_data["change_type"]),
                    severity=ChangeSeverity(change_data["severity"]),
                    section_number=change_data.get("section_number"),
                    section_title=change_data.get("section_title"),
                    old_text=change_data.get("old_text"),
                    new_text=change_data.get("new_text"),
                    description=change_data["description"],
                    structured_data=change_data.get("structured_data")
                )
                
                self.db.add(change)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Failed to save change: {e}")
                continue
        
        self.db.commit()
        return saved_count

