# Purpose: Prompt templates for protocol parsing
# CRITICAL: Precise instructions, structured output format

SYSTEM_PROMPT = """You are an expert clinical research assistant specializing in protocol analysis.
Your task is to analyze protocol amendments and extract structured information about changes.
Always provide responses in valid JSON format.
Be precise and conservative - only extract changes you are confident about."""

EXTRACT_CHANGES_PROMPT = """Analyze the following protocol amendment text and extract all significant changes.

For each change, provide:
- change_type: The category of change (inclusion_criteria, exclusion_criteria, visit_schedule, endpoint, dosing, lab_assessment, safety_monitoring, other)
- severity: critical, moderate, or minor
- section_number: The section number if available (e.g., "5.2.1")
- section_title: The section name
- old_text: What it said before (if mentioned)
- new_text: What it says now
- description: A clear summary of what changed
- structured_data: Any specific parameters (e.g., for criteria: condition, lab_value, range)

PROTOCOL AMENDMENT TEXT:
{amendment_text}

Respond with a JSON array of changes:
{{
  "changes": [
    {{
      "change_type": "inclusion_criteria",
      "severity": "critical",
      "section_number": "5.2",
      "section_title": "Inclusion Criteria",
      "old_text": "...",
      "new_text": "...",
      "description": "Added HbA1c requirement of ≥7.0%",
      "structured_data": {{
        "criterion_id": "I-4",
        "parameter": "HbA1c",
        "operator": "≥",
        "value": "7.0",
        "unit": "%"
      }}
    }}
  ]
}}

IMPORTANT:
1. Only extract changes that are explicitly mentioned
2. Use exact text from the amendment where possible
3. Categorize severity conservatively (when in doubt, use "moderate")
4. If no changes found, return {{"changes": []}}
"""

PROTOCOL_METADATA_PROMPT = """Extract protocol metadata from this amendment text:

TEXT:
{amendment_text}

Extract:
- protocol_number: The protocol identifier (e.g., "PROTO-123", "XYZ-2024-01")
- protocol_title: The full study title
- sponsor: Sponsor organization name
- indication: Medical condition being studied
- phase: Clinical trial phase (I, II, III, IV)
- old_version: Previous version number
- new_version: New version number

Respond with JSON:
{{
  "protocol_number": "...",
  "protocol_title": "...",
  "sponsor": "...",
  "indication": "...",
  "phase": "...",
  "old_version": "...",
  "new_version": "..."
}}

If any field is not found, use null.
"""

