# Purpose: Rules for mapping protocol changes to affected systems
# CRITICAL: Define clear rules for each change type to system mapping

from typing import List, Dict, Any, Callable, Optional
from ..models.protocol_change import ChangeType
from ..models.system_impact import SystemType

class ImpactRule:
    """Represents a rule for mapping changes to systems"""
    
    def __init__(
        self,
        change_type: ChangeType,
        affected_systems: List[SystemType],
        description_template: str = "",
        estimated_hours: Optional[int] = None,
        conditions: Optional[Dict[str, Any]] = None
    ):
        self.change_type = change_type
        self.affected_systems = affected_systems
        self.description_template = description_template
        self.estimated_hours = estimated_hours
        self.conditions = conditions or {}
    
    def applies_to(self, change_data: Dict[str, Any]) -> bool:
        """
        Check if this rule applies to the given change data
        
        Args:
            change_data: Dictionary with change_type, structured_data, etc.
            
        Returns:
            True if rule applies, False otherwise
        """
        # Check change type matches
        if change_data.get("change_type") != self.change_type:
            return False
        
        # Check conditions
        structured_data = change_data.get("structured_data", {})
        
        # Example: LAB_ASSESSMENT only applies if lab_value is present
        if "has_lab_value" in self.conditions:
            if self.conditions["has_lab_value"]:
                if not structured_data.get("lab_value"):
                    return False
        
        # Example: VISIT_SCHEDULE only applies if visit is present
        if "has_visit" in self.conditions:
            if self.conditions["has_visit"]:
                if not structured_data.get("visit"):
                    return False
        
        return True

class RulesEngine:
    """Engine that defines rules for change-to-system mapping"""
    
    # Mapping of change types to affected systems
    CHANGE_TO_SYSTEMS = {
        ChangeType.INCLUSION_CRITERIA: [
            SystemType.EDC,
            SystemType.IRT,
            SystemType.TRAINING,
            SystemType.ECONSENT,
        ],
        ChangeType.EXCLUSION_CRITERIA: [
            SystemType.EDC,
            SystemType.IRT,
            SystemType.TRAINING,
            SystemType.ECONSENT,
        ],
        ChangeType.VISIT_SCHEDULE: [
            SystemType.EDC,
            SystemType.IRT,
            SystemType.ETMF,
            SystemType.TRAINING,
            SystemType.CTMS,
        ],
        ChangeType.ENDPOINT: [
            SystemType.EDC,
            SystemType.ETMF,
            SystemType.TRAINING,
        ],
        ChangeType.DOSING: [
            SystemType.EDC,
            SystemType.IRT,
            SystemType.TRAINING,
        ],
        ChangeType.LAB_ASSESSMENT: [
            SystemType.EDC,
            SystemType.TRAINING,
        ],
        ChangeType.SAFETY_MONITORING: [
            SystemType.EDC,
            SystemType.ETMF,
            SystemType.TRAINING,
        ],
        ChangeType.OTHER: [
            SystemType.ETMF,
            SystemType.TRAINING,
        ],
    }
    
    # Conditional rules that require specific structured_data
    CONDITIONAL_RULES = [
        ImpactRule(
            change_type=ChangeType.LAB_ASSESSMENT,
            affected_systems=[SystemType.EDC, SystemType.TRAINING],
            conditions={"has_lab_value": True}
        ),
    ]
    
    @classmethod
    def _initialize_rules(cls) -> List[ImpactRule]:
        """Initialize all rules including conditional ones"""
        rules = []
        
        # Add standard rules
        for change_type, systems in cls.CHANGE_TO_SYSTEMS.items():
            rules.append(ImpactRule(
                change_type=change_type,
                affected_systems=systems
            ))
        
        # Add conditional rules
        rules.extend(cls.CONDITIONAL_RULES)
        
        return rules
    
    @classmethod
    def get_affected_systems(cls, change_type: ChangeType, change_data: Optional[Dict[str, Any]] = None) -> List[SystemType]:
        """
        Get list of systems affected by a change type
        
        Args:
            change_type: The type of change
            change_data: Optional change data dict for conditional rule evaluation
            
        Returns:
            List of affected system types
        """
        # If no change_data provided, use simple mapping
        if change_data is None:
            return cls.CHANGE_TO_SYSTEMS.get(change_type, [SystemType.ETMF, SystemType.TRAINING])
        
        # Check conditional rules first
        for rule in cls.CONDITIONAL_RULES:
            if rule.applies_to(change_data):
                return rule.affected_systems
        
        # Fall back to standard mapping
        return cls.CHANGE_TO_SYSTEMS.get(change_type, [SystemType.ETMF, SystemType.TRAINING])
    
    @classmethod
    def get_system_severity(cls, change_type: ChangeType, change_severity: str, system_type: SystemType) -> str:
        """
        Calculate impact severity for a system based on change type and severity
        
        Returns: "critical", "high", "medium", or "low"
        """
        # Critical changes always result in critical/high impact
        if change_severity == "critical":
            if system_type in [SystemType.EDC, SystemType.IRT]:
                return "critical"
            return "high"
        
        # Moderate changes
        if change_severity == "moderate":
            if system_type in [SystemType.EDC, SystemType.IRT]:
                return "high"
            if system_type in [SystemType.ETMF, SystemType.TRAINING]:
                return "medium"
            return "medium"
        
        # Minor changes
        if change_severity == "minor":
            if system_type in [SystemType.EDC, SystemType.IRT]:
                return "medium"
            return "low"
        
        return "medium"
    
    @classmethod
    def estimate_hours(cls, change_type: ChangeType, change_severity: str, system_type: SystemType) -> int:
        """
        Estimate hours needed for implementation
        
        Returns: Estimated hours
        """
        base_hours = {
            SystemType.EDC: 4,
            SystemType.IRT: 3,
            SystemType.ETMF: 2,
            SystemType.TRAINING: 2,
            SystemType.ECONSENT: 2,
            SystemType.ECOA: 2,
            SystemType.LMS: 1,
            SystemType.CTMS: 1,
        }
        
        severity_multiplier = {
            "critical": 2.0,
            "moderate": 1.5,
            "minor": 1.0,
        }
        
        base = base_hours.get(system_type, 2)
        multiplier = severity_multiplier.get(change_severity, 1.5)
        
        return int(base * multiplier)

