#!/usr/bin/env python3
"""
Seed test data for Amendment Copilot

Creates a test amendment with realistic protocol changes for testing.
"""

import sys
import os
import uuid
from datetime import datetime

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal
from app.models.amendment import Amendment, AmendmentStatus
from app.models.protocol_change import ProtocolChange, ChangeType, ChangeSeverity

def create_test_data():
    """Create test amendment with changes"""
    db = SessionLocal()
    
    try:
        # Create test amendment
        amendment_id = uuid.uuid4()
        amendment = Amendment(
            id=amendment_id,
            filename="test_amendment_v2.0.pdf",
            file_path="/tmp/test_amendment.pdf",
            file_type="pdf",
            file_size_bytes=1024000,  # 1MB
            protocol_number="TEST-PROTO-001",
            protocol_version_old="v1.0",
            protocol_version_new="v2.0",
            status=AmendmentStatus.PARSED,
            raw_text="Test amendment document content...",
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        
        db.add(amendment)
        db.flush()  # Get ID without committing
        
        # Create test changes
        
        # Change 1: Inclusion Criteria
        change1 = ProtocolChange(
            id=uuid.uuid4(),
            amendment_id=amendment_id,
            change_type=ChangeType.INCLUSION_CRITERIA,
            severity=ChangeSeverity.CRITICAL,
            section_number="5.2.1",
            section_title="Inclusion Criteria",
            old_text="Subjects must have HbA1c < 7.0%",
            new_text="Subjects must have HbA1c ≥ 7.0%",
            description="Added HbA1c requirement of ≥7.0%",
            structured_data={
                "parameter": "HbA1c",
                "operator": ">=",
                "value": "7.0",
                "unit": "%",
                "timepoint": "Screening",
            },
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        db.add(change1)
        
        # Change 2: Visit Schedule
        change2 = ProtocolChange(
            id=uuid.uuid4(),
            amendment_id=amendment_id,
            change_type=ChangeType.VISIT_SCHEDULE,
            severity=ChangeSeverity.MODERATE,
            section_number="6.1",
            section_title="Study Procedures",
            old_text="Week 12 visit",
            new_text="Week 12 and Week 16 visits",
            description="Added Week 16 safety visit",
            structured_data={
                "visit": "Week 16 Safety Visit",
                "visit_day": 112,
                "window_days": 7,
                "procedures": ["Safety labs", "Vital signs", "AE assessment"],
            },
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        db.add(change2)
        
        # Change 3: Lab Assessment
        change3 = ProtocolChange(
            id=uuid.uuid4(),
            amendment_id=amendment_id,
            change_type=ChangeType.LAB_ASSESSMENT,
            severity=ChangeSeverity.MINOR,
            section_number="6.2.3",
            section_title="Laboratory Assessments",
            old_text="Standard screening labs",
            new_text="Standard screening labs plus lipid panel",
            description="Added lipid panel at screening",
            structured_data={
                "lab_value": "Lipid Panel",
                "timepoint": "Screening",
                "tests": ["Total Cholesterol", "LDL", "HDL", "Triglycerides"],
            },
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        db.add(change3)
        
        # Commit all changes
        db.commit()
        
        print(f"✅ Created test amendment:")
        print(f"   Amendment ID: {amendment_id}")
        print(f"   Protocol: {amendment.protocol_number}")
        print(f"   Version: {amendment.protocol_version_old} → {amendment.protocol_version_new}")
        print(f"   Status: {amendment.status.value}")
        print(f"   Changes: 3")
        print()
        print("Next steps:")
        print(f"   1. Analyze impacts: POST /api/v1/amendments/{amendment_id}/analyze-impacts")
        print(f"   2. Generate instructions: POST /api/v1/impacts/{amendment_id}/generate-all-instructions")
        print(f"   3. View impacts: GET /api/v1/amendments/{amendment_id}/impacts")
        print(f"   4. View instructions: GET /api/v1/impacts/amendments/{amendment_id}/instructions")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating test data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("Creating test data...")
    create_test_data()
    print("Done!")

