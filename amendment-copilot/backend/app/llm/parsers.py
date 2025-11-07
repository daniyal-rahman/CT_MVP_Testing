# Purpose: Parse LLM responses into structured data
# CRITICAL: Robust JSON parsing, validation, error handling

import json
from typing import Dict, Any, List
import re

class LLMResponseParser:
    """Parse and validate LLM responses"""
    
    @staticmethod
    def parse_json_response(response: str) -> Dict[str, Any]:
        """
        Extract and parse JSON from LLM response
        Handles cases where JSON is wrapped in markdown code blocks
        """
        # Try direct JSON parse first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        
        # Try extracting JSON from markdown code blocks
        json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        matches = re.findall(json_pattern, response, re.DOTALL)
        
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError:
                pass
        
        # Try finding JSON-like content
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start != -1 and json_end > json_start:
            try:
                return json.loads(response[json_start:json_end])
            except json.JSONDecodeError:
                pass
        
        raise ValueError("Could not parse JSON from LLM response")
    
    @staticmethod
    def validate_changes(changes: List[Dict]) -> List[Dict]:
        """Validate and clean extracted changes"""
        validated = []
        
        valid_change_types = {
            "inclusion_criteria",
            "exclusion_criteria", 
            "visit_schedule",
            "endpoint",
            "dosing",
            "lab_assessment",
            "safety_monitoring",
            "other"
        }
        
        valid_severities = {"critical", "moderate", "minor"}
        
        for change in changes:
            # Validate required fields
            if not change.get("change_type"):
                continue
            if not change.get("description"):
                continue
            
            # Normalize change_type
            change_type = change["change_type"].lower()
            if change_type not in valid_change_types:
                change_type = "other"
            
            # Normalize severity
            severity = change.get("severity", "moderate").lower()
            if severity not in valid_severities:
                severity = "moderate"
            
            validated.append({
                "change_type": change_type,
                "severity": severity,
                "section_number": change.get("section_number", ""),
                "section_title": change.get("section_title", ""),
                "old_text": change.get("old_text", ""),
                "new_text": change.get("new_text", ""),
                "description": change["description"],
                "structured_data": change.get("structured_data", {})
            })
        
        return validated

