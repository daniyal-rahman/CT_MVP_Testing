# Purpose: Map changes to specific systems with details
# CRITICAL: Generate meaningful descriptions for each system impact

from typing import List, Dict, Any, Optional
from ..models.protocol_change import ProtocolChange, ChangeType
from ..models.system_impact import SystemType
from .rules_engine import RulesEngine

class SystemMapper:
    """Maps protocol changes to system impacts"""
    
    # System name mapping
    SYSTEM_NAMES = {
        SystemType.EDC: "EDC (Electronic Data Capture)",
        SystemType.IRT: "IRT (Randomization System)",
        SystemType.ETMF: "eTMF (Electronic Trial Master File)",
        SystemType.TRAINING: "Training Materials",
        SystemType.ECONSENT: "eConsent (Electronic Consent)",
        SystemType.ECOA: "eCOA (Electronic Clinical Outcome Assessment)",
        SystemType.LMS: "LMS (Learning Management System)",
        SystemType.CTMS: "CTMS (Clinical Trial Management System)",
    }
    
    # Template descriptions by system and change type
    SYSTEM_TEMPLATES = {
        SystemType.EDC: {
            ChangeType.INCLUSION_CRITERIA: "Update screening form: Add/modify eligibility field '{field}' with edit check for {condition}",
            ChangeType.EXCLUSION_CRITERIA: "Update screening form: Add/modify exclusion field '{field}' with edit check for {condition}",
            ChangeType.VISIT_SCHEDULE: "Add/modify visit: {visit_name} at {timepoint}",
            ChangeType.LAB_ASSESSMENT: "Add/modify lab panel: {lab_name} at {timepoint}",
            ChangeType.DOSING: "Update dosing fields: {dosing_description}",
            ChangeType.ENDPOINT: "Update endpoint collection: {description}",
            ChangeType.SAFETY_MONITORING: "Update safety monitoring: {description}",
        },
        SystemType.IRT: {
            ChangeType.INCLUSION_CRITERIA: "Update randomization stratification: Add criteria '{field}' as stratification factor",
            ChangeType.EXCLUSION_CRITERIA: "Update randomization stratification: Add exclusion '{field}' as stratification factor",
            ChangeType.DOSING: "Update dosing regimen: {dosing_description}",
            ChangeType.VISIT_SCHEDULE: "Update visit schedule for drug supply calculations",
        },
        SystemType.TRAINING: {
            ChangeType.INCLUSION_CRITERIA: "Update training materials: {section_title} - Eligibility criteria changes",
            ChangeType.EXCLUSION_CRITERIA: "Update training materials: {section_title} - Exclusion criteria changes",
            ChangeType.VISIT_SCHEDULE: "Update training materials: {section_title} - Visit schedule changes",
            ChangeType.DOSING: "Update training materials: {section_title} - Dosing changes",
            ChangeType.LAB_ASSESSMENT: "Update training materials: {section_title} - Lab assessment changes",
        },
    }
    
    @staticmethod
    def _extract_field_name(structured_data: Dict[str, Any], description: str) -> str:
        """Extract field name from structured_data or description"""
        if structured_data.get("parameter"):
            return structured_data["parameter"]
        if structured_data.get("field"):
            return structured_data["field"]
        # Try to extract from description
        if "field" in description.lower():
            # Simple extraction - could be improved
            return "NEW_FIELD"
        return "FIELD_NAME"
    
    @staticmethod
    def _extract_visit_name(structured_data: Dict[str, Any], description: str) -> str:
        """Extract visit name from structured_data or description"""
        if structured_data.get("visit"):
            return structured_data["visit"]
        if structured_data.get("visit_name"):
            return structured_data["visit_name"]
        # Try to extract from description
        return "Visit"
    
    @staticmethod
    def _extract_timepoint(structured_data: Dict[str, Any]) -> str:
        """Extract timepoint from structured_data"""
        if structured_data.get("timepoint"):
            return structured_data["timepoint"]
        if structured_data.get("visit_day"):
            return f"Day {structured_data['visit_day']}"
        return "Baseline"
    
    @staticmethod
    def _extract_lab_name(structured_data: Dict[str, Any]) -> str:
        """Extract lab name from structured_data"""
        if structured_data.get("lab_value"):
            return structured_data["lab_value"]
        if structured_data.get("lab_name"):
            return structured_data["lab_name"]
        return "Lab Panel"
    
    @staticmethod
    def _extract_condition(structured_data: Dict[str, Any], description: str) -> str:
        """Extract condition/check logic from structured_data"""
        operator = structured_data.get("operator", "")
        value = structured_data.get("value", "")
        unit = structured_data.get("unit", "")
        
        if operator and value:
            return f"{operator} {value}{' ' + unit if unit else ''}"
        
        return description[:50] if description else "condition"
    
    @staticmethod
    def _render_description(template: str, change: ProtocolChange, structured_data: Dict[str, Any]) -> str:
        """Render template with extracted values"""
        field = SystemMapper._extract_field_name(structured_data, change.description or "")
        visit_name = SystemMapper._extract_visit_name(structured_data, change.description or "")
        timepoint = SystemMapper._extract_timepoint(structured_data)
        lab_name = SystemMapper._extract_lab_name(structured_data)
        condition = SystemMapper._extract_condition(structured_data, change.description or "")
        dosing_description = change.description or "Dosing change"
        
        return template.format(
            field=field,
            visit_name=visit_name,
            timepoint=timepoint,
            lab_name=lab_name,
            condition=condition,
            dosing_description=dosing_description,
            description=change.description or "Protocol change",
            section_title=change.section_title or "Section"
        )
    
    @staticmethod
    def _get_template(system_type: SystemType, change_type: ChangeType) -> Optional[str]:
        """Get template for system and change type, or return None for default"""
        templates = SystemMapper.SYSTEM_TEMPLATES.get(system_type, {})
        return templates.get(change_type)
    
    @staticmethod
    def generate_impact_description(change: ProtocolChange, system_type: SystemType) -> str:
        """Generate a description of what needs to change in the system"""
        
        change_desc = change.description or "Protocol change"
        structured_data = change.structured_data or {}
        
        # Try to get specific template
        template = SystemMapper._get_template(system_type, change.change_type)
        if template:
            try:
                return SystemMapper._render_description(template, change, structured_data)
            except Exception:
                # Fall through to default if template rendering fails
                pass
        
        # Default descriptions
        descriptions = {
            SystemType.EDC: f"Update EDC system to reflect: {change_desc}. Section: {change.section_title or 'N/A'}",
            SystemType.IRT: f"Update IRT system for: {change_desc}. May require randomization rule changes.",
            SystemType.ETMF: f"Update eTMF documentation: {change_desc}. Ensure protocol version updated.",
            SystemType.TRAINING: f"Update training materials: {change_desc}. Staff retraining may be required.",
            SystemType.ECONSENT: f"Update eConsent forms: {change_desc}. Patient re-consent may be required.",
            SystemType.ECOA: f"Update eCOA forms: {change_desc}. Patient-facing content needs review.",
            SystemType.LMS: f"Update LMS training modules: {change_desc}. Ensure compliance training updated.",
            SystemType.CTMS: f"Update CTMS records: {change_desc}. Study configuration needs review.",
        }
        
        return descriptions.get(system_type, f"Update system for: {change_desc}")
    
    @staticmethod
    def map_change_to_impacts(change: ProtocolChange) -> List[Dict[str, Any]]:
        """
        Map a single protocol change to all affected systems
        
        Returns: List of impact dictionaries ready for database creation
        """
        # Prepare change_data for conditional rule evaluation
        change_data = {
            "change_type": change.change_type,
            "structured_data": change.structured_data or {},
            "description": change.description or "",
        }
        
        # Get affected systems using enhanced rules engine
        affected_systems = RulesEngine.get_affected_systems(change.change_type, change_data)
        impacts = []
        
        for system_type in affected_systems:
            severity = RulesEngine.get_system_severity(
                change.change_type,
                change.severity.value,
                system_type
            )
            
            estimated_hours = RulesEngine.estimate_hours(
                change.change_type,
                change.severity.value,
                system_type
            )
            
            description = SystemMapper.generate_impact_description(change, system_type)
            
            # Use system names mapping
            system_name = SystemMapper.SYSTEM_NAMES.get(system_type, "Unknown System")
            
            impacts.append({
                "system_type": system_type,
                "system_name": system_name,
                "severity": severity,
                "description": description,
                "estimated_hours": estimated_hours,
            })
        
        return impacts

