# Purpose: Instruction generation service
# CRITICAL: Generate copy-pasteable instructions for each system impact

from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
import logging
import uuid
import json
import re

from ..models.amendment import Amendment
from ..models.protocol_change import ProtocolChange, ChangeType
from ..models.system_impact import SystemImpact, SystemType
from ..models.instruction import Instruction, InstructionStatus
from ..instructions.template_engine import TemplateEngine
from ..instructions.validators import InstructionValidator

logger = logging.getLogger(__name__)

class InstructionService:
    """Service for generating instructions"""
    
    def __init__(self, db: Session):
        self.db = db
        self.template_engine = TemplateEngine()
        self.validator = InstructionValidator()
    
    # Template mapping
    TEMPLATE_MAP = {
        "edc": "medidata_edc.j2",
        "ctms": "veeva_ctms.j2",
        "irt": "suvoda_irt.j2",
        "training": "generic_training.j2",
        "etmf": "generic_training.j2",  # Use generic template
        "econsent": "generic_training.j2",
        "ecoa": "generic_training.j2",
        "lms": "generic_training.j2",
    }
    
    def generate_instructions(self, impact_id: str) -> Dict[str, Any]:
        """
        Generate instructions for a system impact
        
        Steps:
        1. Load impact and related change/amendment
        2. Select appropriate template
        3. Generate instruction text
        4. Create Instruction records
        5. Update impact instruction_count
        
        Returns summary of instruction generation
        """
        try:
            impact_uuid = uuid.UUID(impact_id)
            impact = self.db.query(SystemImpact).filter(
                SystemImpact.id == impact_uuid
            ).first()
            
            if not impact:
                raise ValueError(f"Impact {impact_id} not found")
            
            # Load related data
            change = self.db.query(ProtocolChange).filter(
                ProtocolChange.id == impact.change_id
            ).first()
            
            if not change:
                raise ValueError(f"Change {impact.change_id} not found")
            
            amendment = self.db.query(Amendment).filter(
                Amendment.id == impact.amendment_id
            ).first()
            
            if not amendment:
                raise ValueError(f"Amendment {impact.amendment_id} not found")
            
            # Select template
            system_type_key = impact.system_type.value
            template_name = self.TEMPLATE_MAP.get(system_type_key, "generic_training.j2")
            
            # Build config with smart extraction
            config = self._build_config(amendment, change, impact)
            
            # Prepare context
            context = {
                "amendment": {
                    "protocol_number": amendment.protocol_number,
                    "protocol_version_old": amendment.protocol_version_old,
                    "protocol_version_new": amendment.protocol_version_new,
                },
                "change": {
                    "description": change.description,
                    "section_number": change.section_number,
                    "section_title": change.section_title,
                    "old_text": change.old_text,
                    "new_text": change.new_text,
                    "change_type": change.change_type,
                    "severity": change.severity,
                    "structured_data": change.structured_data or {},
                },
                "impact": {
                    "system_name": impact.system_name,
                    "severity": impact.severity.value,
                    "estimated_hours": impact.estimated_hours,
                },
                "config": config,
            }
            
            # Generate instruction text
            instruction_text = self.template_engine.render_template(template_name, context)
            
            # Extract copy-pasteable content from markdown code blocks
            copy_paste_content = self._extract_copy_paste_content(instruction_text, change, amendment)
            
            # Create instruction
            instruction = Instruction(
                impact_id=impact_uuid,
                title=f"Update {impact.system_name}: {change.section_title or 'Protocol Change'}",
                instruction_text=instruction_text,
                copy_paste_content=copy_paste_content.strip(),
                order=0,
                estimated_minutes=impact.estimated_hours * 60 if impact.estimated_hours else 30,
                status=InstructionStatus.PENDING,
                config_data=config,
                validation_checklist=[
                    "Review instruction content",
                    "Verify system access",
                    "Test changes in UAT environment",
                    "Confirm with team",
                ]
            )
            
            # Validate
            instruction_dict = {
                "title": instruction.title,
                "instruction_text": instruction.instruction_text,
                "estimated_minutes": instruction.estimated_minutes,
                "order": instruction.order,
            }
            
            is_valid, errors = self.validator.validate_instruction(instruction_dict)
            if not is_valid:
                raise ValueError(f"Instruction validation failed: {', '.join(errors)}")
            
            # Save
            self.db.add(instruction)
            
            # Update impact instruction_count
            impact.instruction_count = 1
            self.db.commit()
            
            logger.info(f"Generated instruction for impact {impact_id}")
            
            return {
                "impact_id": impact_id,
                "status": "success",
                "instruction_id": str(instruction.id),
                "message": "Instruction generated successfully"
            }
            
        except Exception as e:
            logger.error(f"Error generating instruction for impact {impact_id}: {e}")
            self.db.rollback()
            raise RuntimeError(f"Failed to generate instruction: {e}")
    
    def _build_config(self, amendment: Amendment, change: ProtocolChange, impact: SystemImpact) -> Dict[str, Any]:
        """Build configuration dict with defaults and smart extraction"""
        # Base config
        config = {
            "study_name": "[Your Study Name]",  # TODO: get from user settings
            "protocol_number": amendment.protocol_number or "PROTO-???",
            "protocol_version": amendment.protocol_version_new or "v?.?",
            "protocol_version_old": amendment.protocol_version_old or "v?.?",
            "template_used": self.TEMPLATE_MAP.get(impact.system_type.value, "generic_training.j2"),
            "system_type": impact.system_type.value,
        }
        
        # Apply defaults and extract from structured_data
        config = self._apply_defaults(config, change)
        
        # Get system-specific config
        system_config = self._get_system_specific_config(change, impact)
        config.update(system_config)
        
        return config
    
    def _apply_defaults(self, config: Dict[str, Any], change: ProtocolChange) -> Dict[str, Any]:
        """Apply default values and extract from structured_data"""
        structured_data = change.structured_data or {}
        
        # Defaults
        defaults = {
            "form_name": "Screening Form",
            "field_api_name": "NEW_FIELD__C",
            "field_type": "Text",
            "required": "Yes",
            "task_title": f"Update {change.section_title or 'Protocol Section'}",
        }
        
        # Merge defaults
        config.update(defaults)
        
        # Extract from structured_data
        if structured_data.get("parameter"):
            param = structured_data["parameter"]
            config["field_label"] = param
            # Generate API name: UPPER_CASE with __C suffix
            config["field_api_name"] = param.upper().replace(" ", "_").replace("-", "_") + "__C"
        
        if structured_data.get("lab_value"):
            config["lab_name"] = structured_data["lab_value"]
        
        if structured_data.get("visit"):
            config["visit_name"] = structured_data["visit"]
        
        if structured_data.get("visit_day"):
            config["timepoint"] = f"Day {structured_data['visit_day']}"
        
        # Generate check logic if operator and value present
        if structured_data.get("operator") and structured_data.get("value"):
            operator = structured_data["operator"]
            value = structured_data["value"]
            unit = structured_data.get("unit", "")
            field_name = config.get("field_api_name", "FIELD_NAME")
            
            config["check_logic"] = f"IF {field_name} {operator} {value}"
            config["check_name"] = f"CHECK_{field_name}_{operator.upper()}"
            config["error_message"] = f"{config.get('field_label', 'Field')} must be {operator} {value}{' ' + unit if unit else ''}"
        
        return config
    
    def _get_system_specific_config(self, change: ProtocolChange, impact: SystemImpact) -> Dict[str, Any]:
        """Get system-specific configuration"""
        config = {}
        structured_data = change.structured_data or {}
        
        if impact.system_type == SystemType.EDC:
            # Determine action
            if change.change_type in [ChangeType.INCLUSION_CRITERIA, ChangeType.EXCLUSION_CRITERIA]:
                config["action"] = "add_field"
            elif change.change_type == ChangeType.VISIT_SCHEDULE:
                config["action"] = "modify_visit"
            else:
                config["action"] = "update_form"
            
            config["task_title"] = f"Update EDC: {change.section_title or 'Form Update'}"
            config["form_name"] = structured_data.get("form_name", "Screening Form")
            
            # Generate field JSON if applicable
            if config.get("action") == "add_field":
                config["field_config_json"] = self._generate_field_json(structured_data)
                config["test_cases"] = [
                    self._generate_test_case(change, should_pass=True),
                    self._generate_test_case(change, should_pass=False),
                ]
        
        elif impact.system_type == SystemType.IRT:
            if change.change_type in [ChangeType.INCLUSION_CRITERIA, ChangeType.EXCLUSION_CRITERIA]:
                config["change_type"] = "stratification"
                config["factor_name"] = structured_data.get("parameter", "STRATIFICATION_FACTOR")
            elif change.change_type == ChangeType.DOSING:
                config["change_type"] = "dosing"
            
            config["task_title"] = f"Update IRT: {change.section_title or 'Randomization Update'}"
            config["test_cases"] = [
                self._generate_test_case(change, should_pass=True),
                self._generate_test_case(change, should_pass=False),
            ]
        
        elif impact.system_type == SystemType.TRAINING:
            config["materials"] = [
                {
                    "name": "Protocol Training Deck",
                    "filename": "protocol_training_v2.pptx",
                    "location": "SharePoint/Training/Protocol",
                    "old_text": change.old_text or "Previous content",
                    "new_text": change.new_text or change.description or "Updated content",
                },
                {
                    "name": "Site Manual",
                    "filename": "site_manual_v2.pdf",
                    "location": "SharePoint/Training/Site Manual",
                    "old_text": change.old_text or "Previous content",
                    "new_text": change.new_text or change.description or "Updated content",
                },
            ]
            config["site_impact_text"] = self._generate_site_impact_text(change)
            config["task_title"] = f"Update Training: {change.section_title or 'Training Materials'}"
        
        elif impact.system_type == SystemType.CTMS:
            config["task_title"] = f"Update CTMS: {change.section_title or 'Study Configuration'}"
            if change.change_type == ChangeType.VISIT_SCHEDULE:
                config["milestone_name"] = structured_data.get("visit", "New Visit")
                config["milestone_type"] = "Visit"
        
        return config
    
    def _generate_field_json(self, structured_data: Dict[str, Any]) -> str:
        """Generate JSON config for EDC field"""
        field_config = {
            "field_name": structured_data.get("parameter", "NEW_FIELD").upper().replace(" ", "_") + "__C",
            "field_label": structured_data.get("parameter", "New Field"),
            "data_type": structured_data.get("data_type", "Text"),
            "required": structured_data.get("required", "Yes"),
        }
        
        # Add min/max if present
        if structured_data.get("min_value"):
            field_config["min_value"] = structured_data["min_value"]
        if structured_data.get("max_value"):
            field_config["max_value"] = structured_data["max_value"]
        if structured_data.get("unit"):
            field_config["unit"] = structured_data["unit"]
        
        return json.dumps(field_config, indent=2)
    
    def _generate_test_case(self, change: ProtocolChange, should_pass: bool = True) -> str:
        """Generate test case string"""
        structured_data = change.structured_data or {}
        parameter = structured_data.get("parameter", "Field")
        operator = structured_data.get("operator", "")
        value = structured_data.get("value", "")
        unit = structured_data.get("unit", "")
        
        if should_pass:
            # Generate value that passes
            if operator == ">=":
                test_value = float(value) + 1 if value else "8.0"
            elif operator == "<=":
                test_value = float(value) - 1 if value else "6.0"
            elif operator == ">":
                test_value = float(value) + 0.1 if value else "7.1"
            elif operator == "<":
                test_value = float(value) - 0.1 if value else "6.9"
            else:
                test_value = value or "Valid Value"
            
            return f"Enter {parameter} = {test_value}{' ' + unit if unit else ''} → Should PASS"
        else:
            # Generate value that fails
            if operator == ">=":
                test_value = float(value) - 1 if value else "6.0"
            elif operator == "<=":
                test_value = float(value) + 1 if value else "8.0"
            elif operator == ">":
                test_value = float(value) - 0.1 if value else "6.9"
            elif operator == "<":
                test_value = float(value) + 0.1 if value else "7.1"
            else:
                test_value = "Invalid Value"
            
            return f"Enter {parameter} = {test_value}{' ' + unit if unit else ''} → Should FAIL"
    
    def _generate_site_impact_text(self, change: ProtocolChange) -> str:
        """Generate site impact description text"""
        change_type_map = {
            ChangeType.INCLUSION_CRITERIA: "Eligibility criteria have changed. Please review the updated inclusion criteria and ensure all screening procedures are updated accordingly.",
            ChangeType.EXCLUSION_CRITERIA: "Exclusion criteria have changed. Please review the updated exclusion criteria and ensure all screening procedures are updated accordingly.",
            ChangeType.VISIT_SCHEDULE: "Study visit schedule has changed. Please review the updated visit windows and timing. Patient scheduling may need to be adjusted.",
            ChangeType.DOSING: "Dosing regimen has changed. Please review the updated dosing instructions and ensure all dosing procedures are updated accordingly.",
            ChangeType.LAB_ASSESSMENT: "Laboratory assessment requirements have changed. Please review the updated lab requirements and ensure all lab procedures are updated accordingly.",
            ChangeType.SAFETY_MONITORING: "Safety monitoring requirements have changed. Please review the updated safety monitoring procedures.",
        }
        
        return change_type_map.get(change.change_type, f"Protocol changes have been made to {change.section_title or 'the study'}. Please review the updated procedures.")
    
    def _extract_copy_paste_content(self, instruction_text: str, change: ProtocolChange, amendment: Amendment) -> str:
        """Extract copy-pasteable content from markdown code blocks"""
        # Use regex to find all code blocks
        code_block_pattern = r'```[^\n]*\n(.*?)```'
        matches = re.findall(code_block_pattern, instruction_text, re.DOTALL)
        
        if matches:
            # Combine all code blocks
            return "\n\n".join(matches)
        
        # Fallback: look for "Copy-Paste Content" section
        if "## Copy-Paste Content" in instruction_text:
            sections = instruction_text.split("## Copy-Paste Content")
            if len(sections) > 1:
                return sections[1].strip()
        
        # Final fallback: generate basic content
        return f"""Protocol: {amendment.protocol_number or 'N/A'}
Section: {change.section_title or 'N/A'}
Change: {change.description or 'N/A'}
"""
    
    def generate_all_instructions(self, amendment_id: str) -> Dict[str, Any]:
        """Generate instructions for all impacts of an amendment"""
        try:
            amendment_uuid = uuid.UUID(amendment_id)
            impacts = self.db.query(SystemImpact).filter(
                SystemImpact.amendment_id == amendment_uuid
            ).all()
            
            generated = 0
            failed = 0
            
            for impact in impacts:
                try:
                    self.generate_instructions(str(impact.id))
                    generated += 1
                except Exception as e:
                    logger.error(f"Failed to generate instruction for impact {impact.id}: {e}")
                    failed += 1
            
            return {
                "amendment_id": amendment_id,
                "status": "completed",
                "generated": generated,
                "failed": failed,
                "total": len(impacts),
                "message": f"Generated {generated} instructions, {failed} failed"
            }
            
        except Exception as e:
            logger.error(f"Error generating all instructions for amendment {amendment_id}: {e}")
            raise RuntimeError(f"Failed to generate instructions: {e}")

