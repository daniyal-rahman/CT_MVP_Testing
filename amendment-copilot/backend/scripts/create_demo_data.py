#!/usr/bin/env python3
"""
Demo Data Script for Amendment Copilot

Creates a realistic demo scenario:
- Biotech company using Veeva CTMS
- Protocol amendment with multiple changes
- Full workflow: uploaded → parsed → analyzed → instructions generated

Usage:
    python scripts/create_demo_data.py
    python scripts/create_demo_data.py --clear  # Clear existing data first
"""

import sys
import os
import uuid
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Amendment, ProtocolChange, SystemImpact, Instruction
from app.models.amendment import AmendmentStatus
from app.models.protocol_change import ChangeType, ChangeSeverity
from app.models.system_impact import SystemType, ImpactSeverity
from app.models.instruction import InstructionStatus

def clear_existing_data(db: Session):
    """Clear all existing data"""
    print("Clearing existing data...")
    db.query(Instruction).delete()
    db.query(SystemImpact).delete()
    db.query(ProtocolChange).delete()
    db.query(Amendment).delete()
    db.commit()
    print("✅ Existing data cleared")

def create_demo_amendment(db: Session) -> Amendment:
    """Create demo amendment document"""
    print("\n📄 Creating demo amendment...")
    
    # Create mock file path
    demo_file_path = "./uploads/demo_amendment_v2.0.pdf"
    os.makedirs("./uploads", exist_ok=True)
    
    # Create a placeholder file
    with open(demo_file_path, "w") as f:
        f.write("Demo Amendment Document - Protocol ABC-123 v2.0")
    
    amendment = Amendment(
        filename="Protocol_ABC-123_Amendment_v2.0.pdf",
        file_path=demo_file_path,
        file_size_bytes=102400,  # 100 KB
        file_type="pdf",
        protocol_number="ABC-123",
        protocol_version_old="v1.0",
        protocol_version_new="v2.0",
        status=AmendmentStatus.ANALYSIS_COMPLETE,  # Already processed
        raw_text="""
        PROTOCOL AMENDMENT ABC-123 v2.0
        
        This amendment updates the following:
        
        1. Inclusion Criteria (Section 4.2.1)
           - Added: Age range expanded from 18-65 to 18-75 years
           - Rationale: To include older patient population
        
        2. Visit Schedule (Section 6.1)
           - Added: Additional follow-up visit at Week 24
           - Changed: Screening window extended from 14 to 21 days
        
        3. Dosing Regimen (Section 7.3)
           - Changed: Dose escalation schedule modified
           - New: Additional safety monitoring at Day 7
        
        4. Lab Assessments (Section 8.2)
           - Added: New biomarker panel required at baseline
           - Changed: Frequency of safety labs increased
        """
    )
    
    db.add(amendment)
    db.commit()
    db.refresh(amendment)
    
    print(f"✅ Created amendment: {amendment.protocol_number} ({amendment.id})")
    return amendment

def create_demo_changes(db: Session, amendment: Amendment) -> list[ProtocolChange]:
    """Create demo protocol changes"""
    print("\n📝 Creating protocol changes...")
    
    changes_data = [
        {
            "change_type": ChangeType.INCLUSION_CRITERIA,
            "severity": ChangeSeverity.CRITICAL,
            "section_number": "4.2.1",
            "section_title": "Inclusion Criteria",
            "old_text": "Age 18-65 years",
            "new_text": "Age 18-75 years",
            "description": "Age range expanded from 18-65 to 18-75 years to include older patient population",
            "structured_data": {
                "parameter": "age_range",
                "old_value": "18-65",
                "new_value": "18-75"
            }
        },
        {
            "change_type": ChangeType.VISIT_SCHEDULE,
            "severity": ChangeSeverity.MODERATE,
            "section_number": "6.1",
            "section_title": "Visit Schedule",
            "old_text": "Screening window: 14 days. Follow-up visits at Week 4, 8, 12, 16.",
            "new_text": "Screening window: 21 days. Follow-up visits at Week 4, 8, 12, 16, 24.",
            "description": "Screening window extended from 14 to 21 days. Added additional follow-up visit at Week 24.",
            "structured_data": {
                "screening_window": {"old": 14, "new": 21},
                "visits": {"added": ["Week 24"]}
            }
        },
        {
            "change_type": ChangeType.DOSING,
            "severity": ChangeSeverity.CRITICAL,
            "section_number": "7.3",
            "section_title": "Dosing Regimen",
            "old_text": "Dose escalation: 10mg → 20mg → 40mg at weekly intervals",
            "new_text": "Dose escalation: 10mg → 20mg → 40mg at bi-weekly intervals. Safety monitoring required at Day 7.",
            "description": "Dose escalation schedule modified from weekly to bi-weekly intervals. Added safety monitoring at Day 7.",
            "structured_data": {
                "escalation_interval": {"old": "weekly", "new": "bi-weekly"},
                "safety_monitoring": {"added": ["Day 7"]}
            }
        },
        {
            "change_type": ChangeType.LAB_ASSESSMENT,
            "severity": ChangeSeverity.MODERATE,
            "section_number": "8.2",
            "section_title": "Laboratory Assessments",
            "old_text": "Standard safety labs at baseline and Week 4, 8, 12",
            "new_text": "Standard safety labs plus biomarker panel at baseline. Safety labs at baseline, Week 2, 4, 8, 12",
            "description": "Added new biomarker panel required at baseline. Increased frequency of safety labs.",
            "structured_data": {
                "baseline_tests": {"added": ["biomarker_panel"]},
                "safety_lab_frequency": {"old": [4, 8, 12], "new": [2, 4, 8, 12]}
            }
        }
    ]
    
    changes = []
    for change_data in changes_data:
        change = ProtocolChange(
            amendment_id=amendment.id,
            **change_data
        )
        db.add(change)
        changes.append(change)
    
    db.commit()
    
    for change in changes:
        db.refresh(change)
    
    print(f"✅ Created {len(changes)} protocol changes")
    return changes

def create_demo_impacts(db: Session, amendment: Amendment, changes: list[ProtocolChange]) -> list[SystemImpact]:
    """Create demo system impacts - focusing on Veeva CTMS"""
    print("\n🎯 Creating system impacts...")
    
    # Map changes to impacts
    # Focus on Veeva CTMS but include other systems for realism
    impacts_data = []
    
    for change in changes:
        # Veeva CTMS is always affected for protocol changes
        impacts_data.append({
            "change": change,
            "system_type": SystemType.CTMS,
            "system_name": "Veeva Vault CTMS",
            "severity": ImpactSeverity.HIGH if change.severity == ChangeSeverity.CRITICAL else ImpactSeverity.MEDIUM,
            "description": f"Update Veeva CTMS: {change.description}. Protocol version {amendment.protocol_version_old} → {amendment.protocol_version_new}.",
            "estimated_hours": 4 if change.severity == ChangeSeverity.CRITICAL else 2
        })
        
        # EDC affected for most changes
        if change.change_type in [ChangeType.INCLUSION_CRITERIA, ChangeType.VISIT_SCHEDULE, ChangeType.DOSING, ChangeType.LAB_ASSESSMENT]:
            impacts_data.append({
                "change": change,
                "system_type": SystemType.EDC,
                "system_name": "Medidata Rave EDC",
                "severity": ImpactSeverity.HIGH if change.severity == ChangeSeverity.CRITICAL else ImpactSeverity.MEDIUM,
                "description": f"Update EDC system: {change.description}. Forms and edit checks need revision.",
                "estimated_hours": 6 if change.severity == ChangeSeverity.CRITICAL else 3
            })
        
        # IRT affected for dosing changes
        if change.change_type == ChangeType.DOSING:
            impacts_data.append({
                "change": change,
                "system_type": SystemType.IRT,
                "system_name": "Suvoda IRT",
                "severity": ImpactSeverity.CRITICAL,
                "description": f"Update IRT system: {change.description}. Randomization and drug supply logic needs update.",
                "estimated_hours": 8
            })
        
        # Training affected for critical changes
        if change.severity == ChangeSeverity.CRITICAL:
            impacts_data.append({
                "change": change,
                "system_type": SystemType.TRAINING,
                "system_name": "Training Portal",
                "severity": ImpactSeverity.MEDIUM,
                "description": f"Update training materials: {change.description}. Site staff retraining required.",
                "estimated_hours": 3
            })
    
    impacts = []
    for impact_data in impacts_data:
        impact = SystemImpact(
            amendment_id=amendment.id,
            change_id=impact_data["change"].id,
            system_type=impact_data["system_type"],
            system_name=impact_data["system_name"],
            severity=impact_data["severity"],
            description=impact_data["description"],
            estimated_hours=impact_data["estimated_hours"],
            instruction_count=0
        )
        db.add(impact)
        impacts.append(impact)
    
    db.commit()
    
    for impact in impacts:
        db.refresh(impact)
    
    print(f"✅ Created {len(impacts)} system impacts")
    print(f"   - Veeva CTMS: {len([i for i in impacts if i.system_type == SystemType.CTMS])} impacts")
    print(f"   - EDC: {len([i for i in impacts if i.system_type == SystemType.EDC])} impacts")
    print(f"   - IRT: {len([i for i in impacts if i.system_type == SystemType.IRT])} impacts")
    print(f"   - Training: {len([i for i in impacts if i.system_type == SystemType.TRAINING])} impacts")
    
    return impacts

def create_demo_instructions(db: Session, impacts: list[SystemImpact], amendment: Amendment, changes: dict):
    """Create demo instructions - focusing on Veeva CTMS"""
    print("\n📋 Creating instructions...")
    
    from app.instructions.template_engine import TemplateEngine
    
    template_engine = TemplateEngine()
    instructions_created = 0
    
    # Create instructions for Veeva CTMS impacts
    veeva_impacts = [i for i in impacts if i.system_type == SystemType.CTMS]
    
    for impact in veeva_impacts:
        change = next(c for c in changes if c.id == impact.change_id)
        
        # Generate instruction using template
        # Match the context structure used by InstructionService
        try:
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
                "config": {
                    "template_used": "veeva_ctms.j2",
                    "system_type": "ctms",
                    "protocol_number": amendment.protocol_number,
                    "protocol_version": amendment.protocol_version_new or "v?.?",
                    "protocol_version_old": amendment.protocol_version_old or "v?.?",
                }
            }
            
            instruction_text = template_engine.render_template(
                "veeva_ctms.j2",
                context
            )
            
            # Create copy-paste content
            copy_paste_content = f"""Protocol: {amendment.protocol_number}
Version: {amendment.protocol_version_old} → {amendment.protocol_version_new}
Change: {change.description}
Section: {change.section_title} ({change.section_number})
Impact: {impact.description}
Estimated Time: {impact.estimated_hours} hours"""
            
            instruction = Instruction(
                impact_id=impact.id,
                title=f"Update Veeva CTMS: {change.section_title}",
                order=0,
                estimated_minutes=impact.estimated_hours * 60,
                instruction_text=instruction_text,
                copy_paste_content=copy_paste_content,
                status=InstructionStatus.PENDING,
                config_data={
                    "template_used": "veeva_ctms.j2",
                    "system_type": "ctms",
                    "protocol_number": amendment.protocol_number
                },
                validation_checklist=[
                    "Verify protocol version updated in Veeva",
                    "Confirm all sites have access to new version",
                    "Update study configuration parameters",
                    "Notify study team of changes",
                    "Document in study log"
                ]
            )
            
            db.add(instruction)
            impact.instruction_count = 1
            instructions_created += 1
            
        except Exception as e:
            print(f"⚠️  Warning: Could not generate instruction for impact {impact.id}: {e}")
            continue
    
    db.commit()
    
    print(f"✅ Created {instructions_created} instructions for Veeva CTMS")
    return instructions_created

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Create demo data for Amendment Copilot")
    parser.add_argument("--clear", action="store_true", help="Clear existing data before creating demo")
    args = parser.parse_args()
    
    print("=" * 60)
    print("Amendment Copilot - Demo Data Creator")
    print("=" * 60)
    print("\nScenario: Biotech using Veeva CTMS")
    print("Protocol: ABC-123 v1.0 → v2.0")
    print("=" * 60)
    
    db: Session = SessionLocal()
    
    try:
        if args.clear:
            clear_existing_data(db)
        
        # Create demo data
        amendment = create_demo_amendment(db)
        changes = create_demo_changes(db, amendment)
        impacts = create_demo_impacts(db, amendment, changes)
        instructions_count = create_demo_instructions(db, impacts, amendment, changes)
        
        print("\n" + "=" * 60)
        print("✅ Demo data created successfully!")
        print("=" * 60)
        print(f"\nSummary:")
        print(f"  - Amendment: {amendment.protocol_number} ({amendment.status.value})")
        print(f"  - Changes: {len(changes)}")
        print(f"  - System Impacts: {len(impacts)}")
        print(f"  - Instructions: {instructions_count}")
        print(f"\nView in frontend: http://localhost:3000/amendments/{amendment.id}")
        print("=" * 60)
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error creating demo data: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    main()

