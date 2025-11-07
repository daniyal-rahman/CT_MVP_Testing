# Demo Data Guide

## Quick Start

After setting up the database, create demo data:

```bash
cd backend
source venv/bin/activate
python scripts/create_demo_data.py --clear
```

## What Gets Created

### Demo Scenario: Biotech Using Veeva CTMS

**Protocol**: ABC-123 v1.0 → v2.0

**Amendment Document**: Protocol_ABC-123_Amendment_v2.0.pdf

### Changes Created (4 total)

1. **Inclusion Criteria** (Critical)
   - Age range expanded: 18-65 → 18-75 years
   - Section 4.2.1

2. **Visit Schedule** (Moderate)
   - Screening window: 14 → 21 days
   - Added Week 24 follow-up visit
   - Section 6.1

3. **Dosing Regimen** (Critical)
   - Escalation interval: weekly → bi-weekly
   - Added Day 7 safety monitoring
   - Section 7.3

4. **Lab Assessments** (Moderate)
   - Added biomarker panel at baseline
   - Increased safety lab frequency
   - Section 8.2

### System Impacts Created

- **Veeva CTMS**: 4 impacts (one per change)
- **Medidata Rave EDC**: 4 impacts
- **Suvoda IRT**: 1 impact (dosing change)
- **Training Portal**: 2 impacts (critical changes)

### Instructions Created

- **Veeva CTMS Instructions**: 4 ready-to-use instructions
- Each includes copy-pasteable content
- Validation checklists included

## Story to Tell

1. **The Problem**: 
   - Biotech receives protocol amendment
   - Multiple systems need updates (Veeva CTMS, EDC, IRT, Training)
   - Manual coordination is error-prone and time-consuming

2. **The Solution**:
   - Upload amendment → System parses automatically
   - Impact analysis identifies all affected systems
   - Veeva CTMS instructions generated automatically
   - Copy-pasteable content ready for implementation

3. **The Value**:
   - **Time Saved**: Automated parsing vs manual review
   - **Accuracy**: Systematic impact mapping
   - **Consistency**: Standardized instructions
   - **Visibility**: All impacts in one place

## Viewing the Demo

1. **Frontend**: http://localhost:3000/amendments
   - See the demo amendment in the list
   - Click to view details

2. **Detail Page**: Shows all tabs
   - Overview: Processing status
   - Changes: 4 extracted changes
   - Impacts: System impacts (focus on Veeva CTMS)
   - Instructions: Ready-to-use Veeva CTMS instructions

3. **Veeva CTMS Instructions**:
   - Step-by-step guidance
   - Copy-pasteable content
   - Validation checklist

## Resetting Demo Data

To clear and recreate:

```bash
python scripts/create_demo_data.py --clear
```

To add more without clearing:

```bash
python scripts/create_demo_data.py
```

