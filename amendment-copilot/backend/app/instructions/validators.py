# Purpose: Instruction validation
# CRITICAL: Validate generated instructions before saving

from typing import Dict, Any, List

class InstructionValidator:
    """Validates instruction content"""
    
    @staticmethod
    def validate_instruction(instruction_data: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate instruction data
        
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        if not instruction_data.get("title"):
            errors.append("Title is required")
        
        if not instruction_data.get("instruction_text"):
            errors.append("Instruction text is required")
        
        # Check title length
        title = instruction_data.get("title", "")
        if len(title) > 255:
            errors.append("Title exceeds 255 characters")
        
        # Check estimated minutes
        estimated_minutes = instruction_data.get("estimated_minutes")
        if estimated_minutes is not None and estimated_minutes < 0:
            errors.append("Estimated minutes must be non-negative")
        
        # Check order
        order = instruction_data.get("order", 0)
        if order < 0:
            errors.append("Order must be non-negative")
        
        return len(errors) == 0, errors

