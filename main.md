# Amendment Copilot - Complete Implementation Guide

**Version:** 1.0  
**Target Timeline:** 8-12 weeks  
**Architecture:** Next.js + FastAPI + PostgreSQL + OpenAI/Anthropic

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture & Tech Stack](#architecture--tech-stack)
3. [Naming Conventions & File Structure](#naming-conventions--file-structure)
4. [Phase 1: Infrastructure Setup](#phase-1-infrastructure-setup)
5. [Phase 2: Amendment Upload & Storage](#phase-2-amendment-upload--storage)
6. [Phase 3: LLM-Based Protocol Parsing](#phase-3-llm-based-protocol-parsing)
7. [Phase 4: Impact Mapping Engine](#phase-4-impact-mapping-engine)
8. [Phase 5: Instruction Generation System](#phase-5-instruction-generation-system)
9. [Phase 6: User Interface & Dashboard](#phase-6-user-interface--dashboard)
10. [Phase 7: Progress Tracking & State Management](#phase-7-progress-tracking--state-management)
11. [Phase 8: Testing & Validation](#phase-8-testing--validation)
12. [Common Pitfalls & Debugging Checkpoints](#common-pitfalls--debugging-checkpoints)

---

## Project Overview

### What We're Building
A read-only clinical trial amendment orchestration tool that:
1. Accepts protocol amendment documents (PDF/Word)
2. Parses amendments using LLM to extract changes
3. Maps changes to affected systems (EDC, IRT, eTMF, Training)
4. Generates copy-pasteable instructions for each system
5. Tracks implementation progress

### Core Principle
**"Read everything, tell users what to do, give copy-pasteable instructions - but they stay in control"**

### Success Criteria
- Upload amendment → see impact analysis in <2 minutes
- Generate actionable instructions for 3+ systems
- 80%+ parsing accuracy on test amendments
- Users can copy-paste and complete tasks

---

## Architecture & Tech Stack

### Frontend
- **Framework:** Next.js 14 (App Router)
- **UI Library:** Shadcn/ui + Tailwind CSS
- **State Management:** React Context + Zustand
- **File Upload:** react-dropzone

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **API Style:** RESTful JSON
- **Background Tasks:** Celery + Redis (optional for MVP, can use FastAPI BackgroundTasks)

### Database
- **Primary:** PostgreSQL 15+
- **ORM:** SQLAlchemy 2.0
- **Migrations:** Alembic

### LLM Integration
- **Primary Provider:** OpenAI GPT-4 or Anthropic Claude
- **Fallback:** Configure both, allow switching
- **Library:** openai + anthropic Python SDKs

### File Storage
- **Development:** Local filesystem
- **Production:** AWS S3 or Cloudflare R2

### Authentication
- **Library:** NextAuth.js (Auth.js)
- **Strategy:** Email/password for MVP, OAuth later

---

## Naming Conventions & File Structure

### Critical Naming Rules (MUST FOLLOW)

#### 1. Database Naming
```
Tables: snake_case, plural
  ✅ amendments
  ✅ protocol_changes
  ✅ system_impacts
  ❌ Amendment, protocolChange

Columns: snake_case
  ✅ created_at, user_id, change_type
  ❌ createdAt, userId, changeType

Foreign Keys: {table_singular}_id
  ✅ amendment_id, user_id
  ❌ amendmentId, amendment_fk
```

#### 2. Backend Python Naming
```
Files: snake_case
  ✅ amendment_parser.py
  ✅ llm_service.py
  ❌ amendmentParser.py, LLMService.py

Classes: PascalCase
  ✅ AmendmentParser, LLMService
  ❌ amendment_parser, llmService

Functions/Variables: snake_case
  ✅ parse_amendment, extract_changes
  ❌ parseAmendment, extractChanges

Constants: UPPER_SNAKE_CASE
  ✅ MAX_FILE_SIZE_MB, DEFAULT_LLM_PROVIDER
  ❌ maxFileSize, defaultLlmProvider
```

#### 3. Frontend TypeScript Naming
```
Files: kebab-case
  ✅ amendment-upload.tsx
  ✅ impact-dashboard.tsx
  ❌ AmendmentUpload.tsx, amendment_upload.tsx

Components: PascalCase
  ✅ AmendmentUpload, ImpactDashboard
  ❌ amendmentUpload, impact_dashboard

Hooks: camelCase with "use" prefix
  ✅ useAmendment, useImpactAnalysis
  ❌ UseAmendment, use_amendment

Variables/Functions: camelCase
  ✅ amendmentId, handleUpload
  ❌ amendment_id, HandleUpload
```

#### 4. API Endpoint Naming
```
Pattern: /api/v1/{resource}/{action}
  ✅ POST /api/v1/amendments/upload
  ✅ GET /api/v1/amendments/{id}/impacts
  ✅ POST /api/v1/amendments/{id}/parse
  ❌ POST /api/v1/uploadAmendment
  ❌ GET /api/v1/getImpacts

Response format: snake_case JSON
  ✅ { "amendment_id": "123", "change_count": 5 }
  ❌ { "amendmentId": "123", "changeCount": 5 }
```

### Project File Structure

```
amendment-copilot/
├── frontend/                          # Next.js application
│   ├── src/
│   │   ├── app/                       # Next.js 14 app directory
│   │   │   ├── (auth)/                # Auth-protected routes
│   │   │   │   ├── dashboard/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── amendments/
│   │   │   │   │   ├── page.tsx       # List view
│   │   │   │   │   ├── [id]/
│   │   │   │   │   │   └── page.tsx   # Detail view
│   │   │   │   │   └── upload/
│   │   │   │   │       └── page.tsx
│   │   │   ├── api/                   # API routes (minimal, proxy to backend)
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx
│   │   ├── components/                # Reusable components
│   │   │   ├── ui/                    # Shadcn components
│   │   │   ├── amendment/
│   │   │   │   ├── amendment-upload.tsx
│   │   │   │   ├── parsing-status.tsx
│   │   │   │   └── change-summary.tsx
│   │   │   ├── impact/
│   │   │   │   ├── impact-dashboard.tsx
│   │   │   │   ├── system-impact-card.tsx
│   │   │   │   └── dependency-graph.tsx
│   │   │   └── instructions/
│   │   │       ├── instruction-card.tsx
│   │   │       ├── copy-button.tsx
│   │   │       └── validation-checklist.tsx
│   │   ├── lib/                       # Utilities
│   │   │   ├── api-client.ts          # Backend API client
│   │   │   ├── utils.ts
│   │   │   └── constants.ts
│   │   ├── hooks/                     # Custom React hooks
│   │   │   ├── use-amendment.ts
│   │   │   ├── use-impact-analysis.ts
│   │   │   └── use-clipboard.ts
│   │   ├── types/                     # TypeScript types
│   │   │   ├── amendment.ts
│   │   │   ├── impact.ts
│   │   │   └── instruction.ts
│   │   └── store/                     # Zustand stores
│   │       └── amendment-store.ts
│   ├── public/
│   ├── package.json
│   └── tsconfig.json
│
├── backend/                           # FastAPI application
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry point
│   │   ├── config.py                  # Configuration management
│   │   ├── database.py                # Database connection
│   │   ├── dependencies.py            # FastAPI dependencies
│   │   │
│   │   ├── models/                    # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── base.py                # Base model class
│   │   │   ├── amendment.py
│   │   │   ├── protocol_change.py
│   │   │   ├── system_impact.py
│   │   │   ├── instruction.py
│   │   │   └── task_status.py
│   │   │
│   │   ├── schemas/                   # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── amendment.py
│   │   │   ├── protocol_change.py
│   │   │   ├── impact.py
│   │   │   └── instruction.py
│   │   │
│   │   ├── api/                       # API routes
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── amendments.py      # Amendment CRUD + upload
│   │   │   │   ├── parsing.py         # Parse endpoint
│   │   │   │   ├── impacts.py         # Impact analysis
│   │   │   │   └── instructions.py    # Instruction generation
│   │   │
│   │   ├── services/                  # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── file_service.py        # File upload/storage
│   │   │   ├── llm_service.py         # LLM integration
│   │   │   ├── parsing_service.py     # Amendment parsing orchestration
│   │   │   ├── impact_service.py      # Impact mapping
│   │   │   └── instruction_service.py # Instruction generation
│   │   │
│   │   ├── parsers/                   # Document parsing
│   │   │   ├── __init__.py
│   │   │   ├── base_parser.py         # Abstract base
│   │   │   ├── pdf_parser.py          # PDF extraction
│   │   │   ├── docx_parser.py         # Word extraction
│   │   │   └── text_cleaner.py        # Text preprocessing
│   │   │
│   │   ├── llm/                       # LLM-specific code
│   │   │   ├── __init__.py
│   │   │   ├── providers.py           # OpenAI/Anthropic clients
│   │   │   ├── prompts.py             # Prompt templates
│   │   │   └── parsers.py             # LLM response parsing
│   │   │
│   │   ├── impact_mapping/            # Impact analysis logic
│   │   │   ├── __init__.py
│   │   │   ├── rules_engine.py        # Dependency rules
│   │   │   ├── system_mapper.py       # Map changes to systems
│   │   │   └── severity_calculator.py # Impact severity
│   │   │
│   │   └── instructions/              # Instruction generation
│   │       ├── __init__.py
│   │       ├── template_engine.py     # Template renderer
│   │       ├── templates/             # Jinja2 templates
│   │       │   ├── medidata_edc.j2
│   │       │   ├── veeva_ctms.j2
│   │       │   ├── suvoda_irt.j2
│   │       │   └── generic_training.j2
│   │       └── validators.py          # Instruction validation
│   │
│   ├── alembic/                       # Database migrations
│   │   ├── versions/
│   │   └── env.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_parsing.py
│   │   ├── test_impact_mapping.py
│   │   └── test_instructions.py
│   ├── requirements.txt
│   └── alembic.ini
│
├── docs/                              # Documentation
│   ├── api.md
│   ├── architecture.md
│   └── deployment.md
│
├── scripts/                           # Utility scripts
│   ├── seed_test_data.py
│   └── run_validation.py
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Phase 1: Infrastructure Setup

### Checkpoint 1.1: Environment Setup

**Objective:** Get basic development environment running

**Tasks:**
1. Create project directory structure (use exact structure above)
2. Initialize Git repository
3. Set up virtual environments

**Implementation Steps:**

```bash
# Create root directory
mkdir amendment-copilot && cd amendment-copilot

# Backend setup
mkdir backend && cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy alembic psycopg2-binary python-dotenv pydantic pydantic-settings python-multipart

# Frontend setup
cd ../
npx create-next-app@latest frontend --typescript --tailwind --app --src-dir
cd frontend
npx shadcn-ui@latest init
```

**Validation Criteria:**
- [ ] Backend virtual environment activates without errors
- [ ] `uvicorn` command is available
- [ ] Next.js dev server starts: `npm run dev`
- [ ] No TypeScript compilation errors

**Common Issues:**
- **Python version mismatch:** Ensure Python 3.11+
- **Node version:** Ensure Node 18+
- **Port conflicts:** Backend default 8000, Frontend 3000

---

### Checkpoint 1.2: Database Setup

**Objective:** PostgreSQL database configured and accessible

**Implementation Steps:**

1. **Install PostgreSQL** (or use Docker)
```yaml
# docker-compose.yml
version: '3.8'
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: amendment_user
      POSTGRES_PASSWORD: dev_password_123
      POSTGRES_DB: amendment_copilot
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

2. **Create backend/app/config.py**
```python
# Purpose: Centralize all configuration
# Key settings: DATABASE_URL, LLM_API_KEYS, FILE_STORAGE

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://amendment_user:dev_password_123@localhost:5432/amendment_copilot"
    
    # LLM
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    DEFAULT_LLM_PROVIDER: str = "openai"  # or "anthropic"
    
    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 50
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

3. **Create backend/app/database.py**
```python
# Purpose: Database connection and session management
# Critical: Use a single SessionLocal pattern, no global connections

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency for FastAPI routes"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Validation Criteria:**
- [ ] `docker-compose up` starts PostgreSQL
- [ ] Can connect via psql: `psql -h localhost -U amendment_user -d amendment_copilot`
- [ ] Python can import config: `python -c "from app.config import settings; print(settings.DATABASE_URL)"`
- [ ] No connection errors when running test

**Debugging Steps:**
```python
# Test database connection
from app.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print("Database connected:", result.fetchone())
```

---

### Checkpoint 1.3: Basic API Structure

**Objective:** FastAPI app running with health check endpoint

**Implementation Steps:**

1. **Create backend/app/main.py**
```python
# Purpose: FastAPI application entry point
# Critical: Proper CORS, exception handlers, route registration

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .api.v1 import amendments, parsing, impacts, instructions

app = FastAPI(
    title="Amendment Copilot API",
    version="1.0.0",
    description="Clinical trial amendment orchestration API"
)

# CORS - CRITICAL for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "database": "connected"  # TODO: Add actual DB check
    }

# Register API routes
app.include_router(
    amendments.router,
    prefix=f"{settings.API_V1_PREFIX}/amendments",
    tags=["amendments"]
)

# TODO: Add other routers as they're built
```

2. **Create backend/app/api/v1/__init__.py**
```python
# Empty file to make this a package
```

3. **Create backend/app/api/v1/amendments.py**
```python
# Purpose: Amendment CRUD endpoints
# Start with basic structure, will expand later

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...database import get_db

router = APIRouter()

@router.get("/")
async def list_amendments(db: Session = Depends(get_db)):
    """List all amendments"""
    return {"amendments": []}  # Placeholder

@router.get("/{amendment_id}")
async def get_amendment(amendment_id: str, db: Session = Depends(get_db)):
    """Get single amendment"""
    return {"id": amendment_id, "status": "pending"}  # Placeholder
```

**Validation Criteria:**
- [ ] Start server: `uvicorn app.main:app --reload`
- [ ] Health check works: `curl http://localhost:8000/health`
- [ ] API docs accessible: http://localhost:8000/docs
- [ ] No import errors in terminal

**Common Issues:**
- **Import errors:** Check `__init__.py` files exist in all package directories
- **CORS errors:** Verify frontend URL in CORS middleware
- **Port in use:** Change port with `--port 8001`

---

### Checkpoint 1.4: Frontend-Backend Connection

**Objective:** Frontend can call backend API

**Implementation Steps:**

1. **Create frontend/src/lib/api-client.ts**
```typescript
// Purpose: Centralized API client for backend calls
// Critical: Consistent error handling, type safety

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class APIError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'APIError';
  }
}

async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    throw new APIError(
      response.status,
      `API Error: ${response.statusText}`
    );
  }

  return response.json();
}

export const api = {
  // Health check
  healthCheck: () => fetchAPI<{ status: string }>('/health'),
  
  // Amendments
  listAmendments: () => fetchAPI<any>('/api/v1/amendments'),
  getAmendment: (id: string) => fetchAPI<any>(`/api/v1/amendments/${id}`),
  
  // Add more methods as endpoints are built
};
```

2. **Create frontend/src/app/page.tsx** (basic test page)
```typescript
'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api-client';

export default function Home() {
  const [health, setHealth] = useState<string>('checking...');

  useEffect(() => {
    api.healthCheck()
      .then(data => setHealth(data.status))
      .catch(err => setHealth('error: ' + err.message));
  }, []);

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold">Amendment Copilot</h1>
      <p>Backend Status: {health}</p>
    </div>
  );
}
```

**Validation Criteria:**
- [ ] Frontend displays "Backend Status: healthy"
- [ ] No CORS errors in browser console
- [ ] Network tab shows successful API call

**Debugging Steps:**
```bash
# Terminal 1: Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Terminal 2: Frontend  
cd frontend
npm run dev

# Open browser: http://localhost:3000
# Check console for errors
```

**CRITICAL DEBUGGING CHECKPOINT:**
If frontend shows "error" instead of "healthy":
1. Check backend is running (terminal shows "Application startup complete")
2. Check CORS middleware in `main.py` includes frontend URL
3. Check browser console for error details
4. Test backend directly: `curl http://localhost:8000/health`

---

## Phase 2: Amendment Upload & Storage

### Checkpoint 2.1: Database Models

**Objective:** Define core database schema

**Implementation Steps:**

1. **Create backend/app/models/base.py**
```python
# Purpose: Base model with common fields
# All models inherit from this

from sqlalchemy import Column, DateTime
from sqlalchemy.sql import func
from ..database import Base
import uuid
from sqlalchemy.dialects.postgresql import UUID

class BaseModel(Base):
    __abstract__ = True
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

2. **Create backend/app/models/amendment.py**
```python
# Purpose: Amendment document tracking
# This is the root entity - everything else references this

from sqlalchemy import Column, String, Integer, Text, Enum
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum

class AmendmentStatus(enum.Enum):
    UPLOADED = "uploaded"
    PARSING = "parsing"
    PARSED = "parsed"
    ANALYSIS_COMPLETE = "analysis_complete"
    ERROR = "error"

class Amendment(BaseModel):
    __tablename__ = "amendments"
    
    # File metadata
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    file_type = Column(String(50), nullable=False)  # "pdf" or "docx"
    
    # Protocol identification
    protocol_number = Column(String(100))  # Extracted or user-provided
    protocol_version_old = Column(String(50))  # e.g., "v1.0"
    protocol_version_new = Column(String(50))  # e.g., "v2.0"
    
    # Processing status
    status = Column(Enum(AmendmentStatus), default=AmendmentStatus.UPLOADED)
    
    # Extracted text (for reference)
    raw_text = Column(Text)  # Full extracted text
    
    # Relationships
    changes = relationship("ProtocolChange", back_populates="amendment", cascade="all, delete-orphan")
    impacts = relationship("SystemImpact", back_populates="amendment", cascade="all, delete-orphan")
```

3. **Create backend/app/models/protocol_change.py**
```python
# Purpose: Individual changes extracted from amendment
# Each amendment has multiple changes

from sqlalchemy import Column, String, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .base import BaseModel
import enum

class ChangeType(enum.Enum):
    INCLUSION_CRITERIA = "inclusion_criteria"
    EXCLUSION_CRITERIA = "exclusion_criteria"
    VISIT_SCHEDULE = "visit_schedule"
    ENDPOINT = "endpoint"
    DOSING = "dosing"
    LAB_ASSESSMENT = "lab_assessment"
    SAFETY_MONITORING = "safety_monitoring"
    OTHER = "other"

class ChangeSeverity(enum.Enum):
    CRITICAL = "critical"      # Affects eligibility, primary endpoint
    MODERATE = "moderate"      # Affects procedures, secondary endpoints
    MINOR = "minor"           # Clarifications, administrative

class ProtocolChange(BaseModel):
    __tablename__ = "protocol_changes"
    
    amendment_id = Column(UUID(as_uuid=True), ForeignKey("amendments.id"), nullable=False)
    
    # Change classification
    change_type = Column(Enum(ChangeType), nullable=False)
    severity = Column(Enum(ChangeSeverity), nullable=False)
    
    # Change content
    section_number = Column(String(50))  # e.g., "5.2.1"
    section_title = Column(String(255))  # e.g., "Inclusion Criteria"
    old_text = Column(Text)
    new_text = Column(Text)
    description = Column(Text)  # Human-readable summary
    
    # Structured data (JSON)
    structured_data = Column(JSONB)  # Parsed parameters
    
    # Relationships
    amendment = relationship("Amendment", back_populates="changes")
    impacts = relationship("SystemImpact", back_populates="change")
```

4. **Create backend/app/models/system_impact.py**
```python
# Purpose: Map changes to affected systems
# Links ProtocolChange to specific system updates needed

from sqlalchemy import Column, String, Text, Enum, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .base import BaseModel
import enum

class SystemType(enum.Enum):
    EDC = "edc"
    IRT = "irt"
    ETMF = "etmf"
    TRAINING = "training"
    ECONSENT = "econsent"
    ECOA = "ecoa"
    LMS = "lms"
    CTMS = "ctms"

class ImpactSeverity(enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class SystemImpact(BaseModel):
    __tablename__ = "system_impacts"
    
    amendment_id = Column(UUID(as_uuid=True), ForeignKey("amendments.id"), nullable=False)
    change_id = Column(UUID(as_uuid=True), ForeignKey("protocol_changes.id"), nullable=False)
    
    # System identification
    system_type = Column(Enum(SystemType), nullable=False)
    system_name = Column(String(100))  # e.g., "Medidata Rave", "Veeva Vault"
    
    # Impact details
    severity = Column(Enum(ImpactSeverity), nullable=False)
    description = Column(Text)  # What needs to change
    estimated_hours = Column(Integer)  # Time estimate
    
    # Instructions
    instruction_count = Column(Integer, default=0)
    
    # Relationships
    amendment = relationship("Amendment", back_populates="impacts")
    change = relationship("ProtocolChange", back_populates="impacts")
    instructions = relationship("Instruction", back_populates="impact")
```

5. **Create backend/app/models/instruction.py**
```python
# Purpose: Specific actionable instructions for each impact
# The "copy-pasteable" content users need

from sqlalchemy import Column, String, Text, Enum, ForeignKey, Integer, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from .base import BaseModel
import enum

class InstructionStatus(enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"

class Instruction(BaseModel):
    __tablename__ = "instructions"
    
    impact_id = Column(UUID(as_uuid=True), ForeignKey("system_impacts.id"), nullable=False)
    
    # Instruction metadata
    title = Column(String(255), nullable=False)
    order = Column(Integer, default=0)  # Display order
    estimated_minutes = Column(Integer)
    
    # Content
    instruction_text = Column(Text, nullable=False)  # Markdown formatted
    copy_paste_content = Column(Text)  # The actual copy-pasteable part
    
    # Configuration data (for templates)
    config_data = Column(JSONB)  # Field configs, API calls, etc.
    
    # Validation
    validation_checklist = Column(JSONB)  # List of validation steps
    
    # Status
    status = Column(Enum(InstructionStatus), default=InstructionStatus.PENDING)
    completed_at = Column(String(50))  # Timestamp when marked complete
    
    # Relationships
    impact = relationship("SystemImpact", back_populates="instructions")
```

6. **Create backend/app/models/__init__.py**
```python
# Purpose: Export all models for easy importing
# CRITICAL: Import order matters due to relationships

from .base import BaseModel
from .amendment import Amendment, AmendmentStatus
from .protocol_change import ProtocolChange, ChangeType, ChangeSeverity
from .system_impact import SystemImpact, SystemType, ImpactSeverity
from .instruction import Instruction, InstructionStatus

__all__ = [
    "BaseModel",
    "Amendment",
    "AmendmentStatus",
    "ProtocolChange",
    "ChangeType",
    "ChangeSeverity",
    "SystemImpact",
    "SystemType",
    "ImpactSeverity",
    "Instruction",
    "InstructionStatus",
]
```

**Validation Criteria:**
- [ ] No import errors when running: `python -c "from app.models import Amendment"`
- [ ] All models inherit from BaseModel
- [ ] All foreign keys reference correct tables
- [ ] All enums use consistent naming (UPPER_SNAKE_CASE values)

**CRITICAL DEBUGGING CHECKPOINT:**
If you get import errors:
1. Check all `__init__.py` files exist
2. Verify import order in `models/__init__.py` (base classes first)
3. Test each model individually: `python -c "from app.models.amendment import Amendment"`

---

### Checkpoint 2.2: Database Migrations

**Objective:** Create database tables from models

**Implementation Steps:**

1. **Initialize Alembic**
```bash
cd backend
alembic init alembic
```

2. **Update backend/alembic.ini**
```ini
# Change this line:
sqlalchemy.url = postgresql://amendment_user:dev_password_123@localhost:5432/amendment_copilot

# Or better, use env variable:
# sqlalchemy.url = driver://user:pass@localhost/dbname
```

3. **Update backend/alembic/env.py**
```python
# Add these imports at top
from app.config import settings
from app.database import Base
from app.models import *  # Import all models

# Update target_metadata
target_metadata = Base.metadata

# Update get_url function
def get_url():
    return settings.DATABASE_URL
```

4. **Create migration**
```bash
alembic revision --autogenerate -m "Initial schema"
```

5. **Review migration file**
```bash
# Check alembic/versions/xxxx_initial_schema.py
# Verify it creates all 5 tables:
# - amendments
# - protocol_changes
# - system_impacts  
# - instructions
```

6. **Run migration**
```bash
alembic upgrade head
```

**Validation Criteria:**
- [ ] Migration file created in `alembic/versions/`
- [ ] Migration runs without errors
- [ ] Check database: `psql -h localhost -U amendment_user -d amendment_copilot -c "\dt"`
- [ ] All 5 tables exist
- [ ] Tables have correct columns: `\d amendments`

**Common Issues:**
- **Enum errors:** PostgreSQL creates enum types, make sure they're unique
- **Foreign key errors:** Check table names match exactly (plural, snake_case)
- **Alembic can't find models:** Verify imports in `alembic/env.py`

**CRITICAL ROLLBACK:**
If migration fails:
```bash
alembic downgrade -1  # Undo last migration
# Fix the model
alembic revision --autogenerate -m "Fixed schema"
alembic upgrade head
```

---

### Checkpoint 2.3: File Upload Endpoint

**Objective:** Accept and store amendment files

**Implementation Steps:**

1. **Create backend/app/schemas/amendment.py**
```python
# Purpose: Pydantic schemas for API request/response
# CRITICAL: Use snake_case for all fields (matches DB)

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from ..models.amendment import AmendmentStatus

class AmendmentCreate(BaseModel):
    protocol_number: Optional[str] = None
    protocol_version_old: Optional[str] = None
    protocol_version_new: Optional[str] = None

class AmendmentResponse(BaseModel):
    id: str
    filename: str
    file_size_bytes: int
    file_type: str
    protocol_number: Optional[str]
    status: AmendmentStatus
    created_at: datetime
    
    class Config:
        from_attributes = True  # Allows ORM model conversion

class AmendmentList(BaseModel):
    amendments: list[AmendmentResponse]
    total: int
```

2. **Create backend/app/services/file_service.py**
```python
# Purpose: Handle file storage and validation
# CRITICAL: Validate file types, sizes, handle errors

import os
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException
from ..config import settings

class FileService:
    """Handles file upload and storage"""
    
    ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc"}
    
    def __init__(self):
        # Create upload directory if doesn't exist
        Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, file: UploadFile) -> None:
        """Validate file type and size"""
        # Check extension
        ext = Path(file.filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {self.ALLOWED_EXTENSIONS}"
            )
        
        # Check size (if file.size is available)
        if hasattr(file, 'size') and file.size:
            max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
            if file.size > max_bytes:
                raise HTTPException(
                    status_code=400,
                    detail=f"File too large. Max: {settings.MAX_FILE_SIZE_MB}MB"
                )
    
    async def save_file(self, file: UploadFile, amendment_id: str) -> tuple[str, int]:
        """
        Save uploaded file to disk
        Returns: (file_path, file_size_bytes)
        """
        self.validate_file(file)
        
        # Generate safe filename: {amendment_id}_{original_name}
        safe_filename = f"{amendment_id}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
        
        # Save file
        file_size = 0
        with open(file_path, "wb") as buffer:
            content = await file.read()
            file_size = len(content)
            buffer.write(content)
        
        return file_path, file_size
    
    def delete_file(self, file_path: str) -> None:
        """Delete file from disk"""
        if os.path.exists(file_path):
            os.remove(file_path)
```

3. **Update backend/app/api/v1/amendments.py**
```python
# Purpose: Amendment upload and CRUD endpoints
# CRITICAL: Proper error handling, transaction management

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from ...database import get_db
from ...models.amendment import Amendment, AmendmentStatus
from ...schemas.amendment import AmendmentResponse, AmendmentList
from ...services.file_service import FileService

router = APIRouter()
file_service = FileService()

@router.post("/upload", response_model=AmendmentResponse)
async def upload_amendment(
    file: UploadFile = File(...),
    protocol_number: Optional[str] = Form(None),
    protocol_version_old: Optional[str] = Form(None),
    protocol_version_new: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload an amendment file
    
    Args:
        file: PDF or DOCX file
        protocol_number: Optional protocol identifier
        protocol_version_old: Old version (e.g., "v1.0")
        protocol_version_new: New version (e.g., "v2.0")
    """
    try:
        # Generate amendment ID
        amendment_id = str(uuid.uuid4())
        
        # Save file
        file_path, file_size = await file_service.save_file(file, amendment_id)
        
        # Determine file type
        file_type = "pdf" if file.filename.endswith(".pdf") else "docx"
        
        # Create database record
        amendment = Amendment(
            id=amendment_id,
            filename=file.filename,
            file_path=file_path,
            file_size_bytes=file_size,
            file_type=file_type,
            protocol_number=protocol_number,
            protocol_version_old=protocol_version_old,
            protocol_version_new=protocol_version_new,
            status=AmendmentStatus.UPLOADED
        )
        
        db.add(amendment)
        db.commit()
        db.refresh(amendment)
        
        return amendment
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        # Clean up file if DB insert fails
        if 'file_path' in locals():
            file_service.delete_file(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=AmendmentList)
async def list_amendments(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all amendments"""
    amendments = db.query(Amendment).offset(skip).limit(limit).all()
    total = db.query(Amendment).count()
    
    return {
        "amendments": amendments,
        "total": total
    }

@router.get("/{amendment_id}", response_model=AmendmentResponse)
async def get_amendment(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get single amendment by ID"""
    amendment = db.query(Amendment).filter(Amendment.id == amendment_id).first()
    
    if not amendment:
        raise HTTPException(status_code=404, detail="Amendment not found")
    
    return amendment

@router.delete("/{amendment_id}")
async def delete_amendment(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Delete amendment and associated file"""
    amendment = db.query(Amendment).filter(Amendment.id == amendment_id).first()
    
    if not amendment:
        raise HTTPException(status_code=404, detail="Amendment not found")
    
    # Delete file
    file_service.delete_file(amendment.file_path)
    
    # Delete database record (cascade will delete related records)
    db.delete(amendment)
    db.commit()
    
    return {"status": "deleted", "id": amendment_id}
```

**Validation Criteria:**
- [ ] Upload endpoint works: Test with Postman/curl
- [ ] File saved to `backend/uploads/` directory
- [ ] Database record created in `amendments` table
- [ ] Can retrieve amendment via GET endpoint
- [ ] Error handling works (try invalid file type)

**Test Commands:**
```bash
# Test upload
curl -X POST "http://localhost:8000/api/v1/amendments/upload" \
  -F "file=@test_amendment.pdf" \
  -F "protocol_number=PROTO-123" \
  -F "protocol_version_old=v1.0" \
  -F "protocol_version_new=v2.0"

# Test list
curl "http://localhost:8000/api/v1/amendments/"

# Test get
curl "http://localhost:8000/api/v1/amendments/{id}"
```

**CRITICAL DEBUGGING CHECKPOINT:**
If upload fails:
1. Check `uploads/` directory exists and is writable
2. Verify file size isn't exceeding limit
3. Check database connection is working
4. Look for error in FastAPI logs
5. Test with small PDF (<1MB) first

---

### Checkpoint 2.4: Frontend Upload Component

**Objective:** User can upload amendments via UI

**Implementation Steps:**

1. **Install dependencies**
```bash
cd frontend
npm install react-dropzone
```

2. **Create frontend/src/types/amendment.ts**
```typescript
// Purpose: TypeScript types matching backend schemas
// CRITICAL: Keep in sync with backend schemas

export enum AmendmentStatus {
  UPLOADED = 'uploaded',
  PARSING = 'parsing',
  PARSED = 'parsed',
  ANALYSIS_COMPLETE = 'analysis_complete',
  ERROR = 'error',
}

export interface Amendment {
  id: string;
  filename: string;
  file_size_bytes: number;
  file_type: string;
  protocol_number?: string;
  protocol_version_old?: string;
  protocol_version_new?: string;
  status: AmendmentStatus;
  created_at: string;
}

export interface AmendmentList {
  amendments: Amendment[];
  total: number;
}
```

3. **Update frontend/src/lib/api-client.ts**
```typescript
// Add amendment-specific methods

import type { Amendment, AmendmentList } from '@/types/amendment';

// ... existing code ...

export const api = {
  // ... existing methods ...
  
  // Amendments
  uploadAmendment: async (
    file: File,
    metadata?: {
      protocol_number?: string;
      protocol_version_old?: string;
      protocol_version_new?: string;
    }
  ): Promise<Amendment> => {
    const formData = new FormData();
    formData.append('file', file);
    
    if (metadata?.protocol_number) {
      formData.append('protocol_number', metadata.protocol_number);
    }
    if (metadata?.protocol_version_old) {
      formData.append('protocol_version_old', metadata.protocol_version_old);
    }
    if (metadata?.protocol_version_new) {
      formData.append('protocol_version_new', metadata.protocol_version_new);
    }
    
    const response = await fetch(`${API_BASE_URL}/api/v1/amendments/upload`, {
      method: 'POST',
      body: formData,
      // Don't set Content-Type - browser will set it with boundary
    });
    
    if (!response.ok) {
      throw new APIError(response.status, await response.text());
    }
    
    return response.json();
  },
  
  listAmendments: (): Promise<AmendmentList> => 
    fetchAPI('/api/v1/amendments'),
  
  getAmendment: (id: string): Promise<Amendment> => 
    fetchAPI(`/api/v1/amendments/${id}`),
  
  deleteAmendment: (id: string): Promise<{ status: string }> => 
    fetchAPI(`/api/v1/amendments/${id}`, { method: 'DELETE' }),
};
```

4. **Create frontend/src/components/amendment/amendment-upload.tsx**
```typescript
// Purpose: Drag-and-drop file upload component
// CRITICAL: Proper error handling, loading states

'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { api } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface UploadState {
  uploading: boolean;
  error: string | null;
  success: boolean;
}

export function AmendmentUpload({ onUploadComplete }: {
  onUploadComplete?: (amendmentId: string) => void;
}) {
  const [state, setState] = useState<UploadState>({
    uploading: false,
    error: null,
    success: false,
  });
  
  const [metadata, setMetadata] = useState({
    protocol_number: '',
    protocol_version_old: '',
    protocol_version_new: '',
  });

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;
    
    const file = acceptedFiles[0];
    
    setState({ uploading: true, error: null, success: false });
    
    try {
      const result = await api.uploadAmendment(file, metadata);
      
      setState({ uploading: false, error: null, success: true });
      
      // Reset form
      setMetadata({
        protocol_number: '',
        protocol_version_old: '',
        protocol_version_new: '',
      });
      
      // Notify parent
      if (onUploadComplete) {
        onUploadComplete(result.id);
      }
      
    } catch (error: any) {
      setState({
        uploading: false,
        error: error.message || 'Upload failed',
        success: false,
      });
    }
  }, [metadata, onUploadComplete]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/msword': ['.doc'],
    },
    maxFiles: 1,
    disabled: state.uploading,
  });

  return (
    <div className="space-y-6">
      {/* Metadata Form */}
      <div className="space-y-4">
        <div>
          <Label htmlFor="protocol_number">Protocol Number (Optional)</Label>
          <Input
            id="protocol_number"
            value={metadata.protocol_number}
            onChange={(e) => setMetadata(m => ({ ...m, protocol_number: e.target.value }))}
            placeholder="e.g., PROTO-123"
          />
        </div>
        
        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="version_old">Old Version</Label>
            <Input
              id="version_old"
              value={metadata.protocol_version_old}
              onChange={(e) => setMetadata(m => ({ ...m, protocol_version_old: e.target.value }))}
              placeholder="e.g., v1.0"
            />
          </div>
          
          <div>
            <Label htmlFor="version_new">New Version</Label>
            <Input
              id="version_new"
              value={metadata.protocol_version_new}
              onChange={(e) => setMetadata(m => ({ ...m, protocol_version_new: e.target.value }))}
              placeholder="e.g., v2.0"
            />
          </div>
        </div>
      </div>

      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
          transition-colors
          ${isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'}
          ${state.uploading ? 'opacity-50 cursor-not-allowed' : 'hover:border-blue-400'}
        `}
      >
        <input {...getInputProps()} />
        
        {state.uploading ? (
          <p className="text-gray-600">Uploading...</p>
        ) : isDragActive ? (
          <p className="text-blue-600">Drop the file here...</p>
        ) : (
          <div className="space-y-2">
            <p className="text-gray-600">
              Drag & drop an amendment file here, or click to select
            </p>
            <p className="text-sm text-gray-500">
              Supported: PDF, DOCX (max 50MB)
            </p>
          </div>
        )}
      </div>

      {/* Status Messages */}
      {state.error && (
        <Alert variant="destructive">
          <AlertDescription>{state.error}</AlertDescription>
        </Alert>
      )}
      
      {state.success && (
        <Alert>
          <AlertDescription>
            Amendment uploaded successfully! Processing will begin shortly.
          </AlertDescription>
        </Alert>
      )}
    </div>
  );
}
```

5. **Create upload page: frontend/src/app/(auth)/amendments/upload/page.tsx**
```typescript
'use client';

import { useRouter } from 'next/navigation';
import { AmendmentUpload } from '@/components/amendment/amendment-upload';

export default function UploadAmendmentPage() {
  const router = useRouter();

  const handleUploadComplete = (amendmentId: string) => {
    // Redirect to amendment detail page
    router.push(`/amendments/${amendmentId}`);
  };

  return (
    <div className="container max-w-3xl py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold">Upload Amendment</h1>
        <p className="text-gray-600 mt-2">
          Upload a protocol amendment document to begin analysis
        </p>
      </div>

      <AmendmentUpload onUploadComplete={handleUploadComplete} />
    </div>
  );
}
```

**Validation Criteria:**
- [ ] Can drag-and-drop PDF file onto dropzone
- [ ] Can click to select file via file picker
- [ ] Upload shows loading state
- [ ] Success message appears after upload
- [ ] Error message shows for invalid files
- [ ] Redirects to amendment detail page after success

**CRITICAL DEBUGGING CHECKPOINT:**
If upload doesn't work:
1. Open browser DevTools Network tab
2. Check if POST request is sent to `/api/v1/amendments/upload`
3. Look at request payload (should be FormData with file)
4. Check response status code and body
5. Verify CORS headers in response
6. Check backend terminal for errors

**Common Issues:**
- **CORS error:** Add frontend URL to CORS middleware in `main.py`
- **File not appearing:** Check `Content-Type` isn't set (browser should set it)
- **401 Unauthorized:** Authentication not implemented yet, ignore for now
- **File size error:** Try smaller file or increase `MAX_FILE_SIZE_MB`

---

## Phase 3: LLM-Based Protocol Parsing

### Checkpoint 3.1: Document Text Extraction

**Objective:** Extract text from PDF and DOCX files

**Implementation Steps:**

1. **Install dependencies**
```bash
cd backend
pip install pypdf python-docx
```

2. **Create backend/app/parsers/base_parser.py**
```python
# Purpose: Abstract base class for document parsers
# Pattern: Strategy pattern for different file types

from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseParser(ABC):
    """Abstract base class for document parsers"""
    
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """Extract raw text from document"""
        pass
    
    @abstractmethod
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract document metadata"""
        pass
```

3. **Create backend/app/parsers/pdf_parser.py**
```python
# Purpose: Extract text from PDF files
# CRITICAL: Handle multi-column layouts, tables, headers/footers

from pypdf import PdfReader
from typing import Dict, Any
from .base_parser import BaseParser

class PDFParser(BaseParser):
    """Extract text from PDF files"""
    
    def extract_text(self, file_path: str) -> str:
        """Extract all text from PDF"""
        try:
            reader = PdfReader(file_path)
            
            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            # Join with double newline between pages
            full_text = "\n\n".join(text_parts)
            
            return full_text
            
        except Exception as e:
            raise RuntimeError(f"Failed to extract text from PDF: {e}")
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract PDF metadata"""
        try:
            reader = PdfReader(file_path)
            
            metadata = {
                "page_count": len(reader.pages),
                "pdf_version": reader.pdf_header,
            }
            
            # Try to extract document info
            if reader.metadata:
                metadata.update({
                    "title": reader.metadata.get("/Title", ""),
                    "author": reader.metadata.get("/Author", ""),
                    "subject": reader.metadata.get("/Subject", ""),
                    "creator": reader.metadata.get("/Creator", ""),
                })
            
            return metadata
            
        except Exception as e:
            return {"error": str(e)}
```

4. **Create backend/app/parsers/docx_parser.py**
```python
# Purpose: Extract text from Word documents
# CRITICAL: Preserve section structure, handle tables

from docx import Document
from typing import Dict, Any
from .base_parser import BaseParser

class DOCXParser(BaseParser):
    """Extract text from DOCX files"""
    
    def extract_text(self, file_path: str) -> str:
        """Extract all text from DOCX"""
        try:
            doc = Document(file_path)
            
            text_parts = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                table_text = self._extract_table_text(table)
                if table_text:
                    text_parts.append(table_text)
            
            return "\n\n".join(text_parts)
            
        except Exception as e:
            raise RuntimeError(f"Failed to extract text from DOCX: {e}")
    
    def _extract_table_text(self, table) -> str:
        """Extract text from a Word table"""
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            rows.append(" | ".join(cells))
        return "\n".join(rows)
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract DOCX metadata"""
        try:
            doc = Document(file_path)
            core_props = doc.core_properties
            
            return {
                "paragraph_count": len(doc.paragraphs),
                "table_count": len(doc.tables),
                "title": core_props.title or "",
                "author": core_props.author or "",
                "subject": core_props.subject or "",
                "created": core_props.created.isoformat() if core_props.created else None,
                "modified": core_props.modified.isoformat() if core_props.modified else None,
            }
            
        except Exception as e:
            return {"error": str(e)}
```

5. **Create backend/app/parsers/text_cleaner.py**
```python
# Purpose: Clean and normalize extracted text
# CRITICAL: Remove artifacts, normalize whitespace, preserve structure

import re

class TextCleaner:
    """Clean and normalize extracted text"""
    
    @staticmethod
    def clean(text: str) -> str:
        """Apply all cleaning steps"""
        text = TextCleaner.remove_extra_whitespace(text)
        text = TextCleaner.normalize_line_breaks(text)
        text = TextCleaner.remove_page_numbers(text)
        text = TextCleaner.remove_headers_footers(text)
        return text
    
    @staticmethod
    def remove_extra_whitespace(text: str) -> str:
        """Remove excessive spaces"""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        # Remove spaces at line start/end
        text = '\n'.join(line.strip() for line in text.split('\n'))
        return text
    
    @staticmethod
    def normalize_line_breaks(text: str) -> str:
        """Normalize line breaks"""
        # Replace multiple newlines with max 2
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text
    
    @staticmethod
    def remove_page_numbers(text: str) -> str:
        """Remove common page number patterns"""
        # Pattern: "Page X of Y" or just "X" at line start
        text = re.sub(r'^\s*Page\s+\d+\s+of\s+\d+\s*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        return text
    
    @staticmethod
    def remove_headers_footers(text: str) -> str:
        """Remove common header/footer patterns"""
        # Pattern: "CONFIDENTIAL" or "Protocol XYZ-123" repeated
        lines = text.split('\n')
        
        # Remove lines that appear too frequently (likely headers/footers)
        line_counts = {}
        for line in lines:
            if line.strip():
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # If line appears more than 5 times, likely header/footer
        cleaned_lines = []
        for line in lines:
            if line_counts.get(line, 0) <= 5:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
```

6. **Create backend/app/parsers/__init__.py**
```python
# Purpose: Factory pattern for parser selection

from .base_parser import BaseParser
from .pdf_parser import PDFParser
from .docx_parser import DOCXParser
from .text_cleaner import TextCleaner

def get_parser(file_type: str) -> BaseParser:
    """Factory function to get appropriate parser"""
    if file_type == "pdf":
        return PDFParser()
    elif file_type in ["docx", "doc"]:
        return DOCXParser()
    else:
        raise ValueError(f"Unsupported file type: {file_type}")

__all__ = ["get_parser", "TextCleaner", "BaseParser"]
```

**Validation Criteria:**
- [ ] Can extract text from PDF
- [ ] Can extract text from DOCX
- [ ] Text cleaning removes obvious artifacts
- [ ] Metadata extraction works

**Test Script:**
```python
# backend/test_parsing.py
from app.parsers import get_parser, TextCleaner

# Test PDF
pdf_parser = get_parser("pdf")
text = pdf_parser.extract_text("uploads/test.pdf")
metadata = pdf_parser.extract_metadata("uploads/test.pdf")

print("PDF Text (first 500 chars):")
print(text[:500])
print("\nMetadata:")
print(metadata)

# Test cleaning
cleaned = TextCleaner.clean(text)
print("\nCleaned Text (first 500 chars):")
print(cleaned[:500])
```

**CRITICAL DEBUGGING CHECKPOINT:**
If text extraction fails:
1. Test with simple PDF first (not scanned)
2. Check if PDF is encrypted/password-protected
3. Verify pypdf and python-docx are installed
4. Try extracting just first page to isolate issues
5. For DOCX, check if file is corrupted (try opening in Word)

---

### Checkpoint 3.2: LLM Service Setup

**Objective:** Integrate OpenAI/Anthropic APIs for parsing

**Implementation Steps:**

1. **Install LLM SDKs**
```bash
cd backend
pip install openai anthropic
```

2. **Update backend/.env**
```bash
OPENAI_API_KEY=sk-...your-key...
ANTHROPIC_API_KEY=sk-ant-...your-key...
DEFAULT_LLM_PROVIDER=openai
```

3. **Create backend/app/llm/providers.py**
```python
# Purpose: LLM provider clients
# CRITICAL: Handle rate limits, retries, errors consistently

import openai
import anthropic
from typing import Dict, Any, Optional
from ..config import settings

class LLMProvider:
    """Base class for LLM providers"""
    
    def __init__(self):
        self.provider_name = "base"
    
    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None
    ) -> str:
        """Generate completion"""
        raise NotImplementedError

class OpenAIProvider(LLMProvider):
    """OpenAI GPT-4 provider"""
    
    def __init__(self):
        super().__init__()
        self.provider_name = "openai"
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4-turbo-preview"  # or gpt-4
    
    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None
    ) -> str:
        """Generate completion with GPT-4"""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        # Add JSON mode if requested
        if response_format:
            kwargs["response_format"] = response_format
        
        try:
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
            
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {e}")

class AnthropicProvider(LLMProvider):
    """Anthropic Claude provider"""
    
    def __init__(self):
        super().__init__()
        self.provider_name = "anthropic"
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-opus-20240229"  # or claude-3-sonnet
    
    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None
    ) -> str:
        """Generate completion with Claude"""
        
        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        if system_prompt:
            kwargs["system"] = system_prompt
        
        try:
            response = self.client.messages.create(**kwargs)
            return response.content[0].text
            
        except Exception as e:
            raise RuntimeError(f"Anthropic API error: {e}")

def get_llm_provider(provider_name: Optional[str] = None) -> LLMProvider:
    """Factory function to get LLM provider"""
    name = provider_name or settings.DEFAULT_LLM_PROVIDER
    
    if name == "openai":
        return OpenAIProvider()
    elif name == "anthropic":
        return AnthropicProvider()
    else:
        raise ValueError(f"Unknown provider: {name}")
```

4. **Create backend/app/llm/prompts.py**
```python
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
```

5. **Create backend/app/llm/parsers.py**
```python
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
```

**Validation Criteria:**
- [ ] Can instantiate OpenAI provider
- [ ] Can instantiate Anthropic provider
- [ ] Test API call works: `provider.complete("Say hello")`
- [ ] JSON parsing handles various formats
- [ ] Validation catches invalid data

**Test Script:**
```python
# backend/test_llm.py
from app.llm.providers import get_llm_provider
from app.llm.prompts import SYSTEM_PROMPT

provider = get_llm_provider("openai")

response = provider.complete(
    prompt="Extract changes from: 'Added inclusion criterion: HbA1c ≥7.0%'",
    system_prompt=SYSTEM_PROMPT,
    temperature=0.0
)

print("LLM Response:")
print(response)
```

**CRITICAL DEBUGGING CHECKPOINT:**
If LLM calls fail:
1. Verify API key is set: `echo $OPENAI_API_KEY`
2. Check API key is valid (try in OpenAI playground)
3. Check rate limits (new accounts have lower limits)
4. Test with simple prompt first
5. Check error message for specific issue (auth, rate limit, etc.)

---

### Checkpoint 3.3: Parsing Service Implementation

**Objective:** Orchestrate full parsing workflow

**Implementation Steps:**

1. **Create backend/app/services/parsing_service.py**
```python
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
        try:
            # Load amendment
            amendment = self.db.query(Amendment).filter(
                Amendment.id == amendment_id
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
            change_count = self._save_changes(amendment_id, changes)
            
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
                max_tokens=500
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
            max_tokens=4000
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
        saved_count = 0
        
        for change_data in changes:
            try:
                change = ProtocolChange(
                    amendment_id=amendment_id,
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
```

2. **Create backend/app/api/v1/parsing.py**
```python
# Purpose: API endpoint to trigger parsing
# Pattern: Async processing (for MVP, can be synchronous)

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from ...database import get_db
from ...services.parsing_service import ParsingService
from ...schemas.amendment import AmendmentResponse

router = APIRouter()

@router.post("/{amendment_id}/parse", response_model=dict)
async def parse_amendment(
    amendment_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Trigger parsing of an amendment
    
    This will:
    1. Extract text from the document
    2. Use LLM to identify changes
    3. Save changes to database
    
    For MVP, this is synchronous. In production, should be async job.
    """
    parsing_service = ParsingService(db)
    
    try:
        # For MVP: synchronous parsing
        # For production: background_tasks.add_task(parsing_service.parse_amendment, amendment_id)
        
        result = parsing_service.parse_amendment(amendment_id)
        
        return {
            "status": "completed",
            "amendment_id": amendment_id,
            "change_count": result["change_count"],
            "message": f"Successfully extracted {result['change_count']} changes"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Parsing failed: {str(e)}"
        )

@router.get("/{amendment_id}/changes")
async def get_changes(
    amendment_id: str,
    db: Session = Depends(get_db)
):
    """Get all extracted changes for an amendment"""
    from ...models.protocol_change import ProtocolChange
    
    changes = db.query(ProtocolChange).filter(
        ProtocolChange.amendment_id == amendment_id
    ).all()
    
    return {
        "amendment_id": amendment_id,
        "change_count": len(changes),
        "changes": [
            {
                "id": str(change.id),
                "change_type": change.change_type.value,
                "severity": change.severity.value,
                "section_number": change.section_number,
                "section_title": change.section_title,
                "description": change.description,
                "old_text": change.old_text,
                "new_text": change.new_text,
                "structured_data": change.structured_data,
            }
            for change in changes
        ]
    }
```

3. **Register parsing router in backend/app/main.py**
```python
# Add to existing routers
from .api.v1 import amendments, parsing

app.include_router(
    parsing.router,
    prefix=f"{settings.API_V1_PREFIX}/amendments",
    tags=["parsing"]
)
```

**Validation Criteria:**
- [ ] Upload amendment → get amendment_id
- [ ] Call parse endpoint → status: "completed"
- [ ] Call get_changes endpoint → see extracted changes
- [ ] Changes saved to database (check `protocol_changes` table)
- [ ] Amendment status updated to "parsed"

**Test Workflow:**
```bash
# 1. Upload amendment
curl -X POST "http://localhost:8000/api/v1/amendments/upload" \
  -F "file=@test_amendment.pdf" \
  -F "protocol_number=TEST-001"

# Response: {"id": "abc-123-...", ...}

# 2. Trigger parsing
curl -X POST "http://localhost:8000/api/v1/amendments/abc-123-.../parse"

# 3. Get changes
curl "http://localhost:8000/api/v1/amendments/abc-123-.../changes"
```

**CRITICAL DEBUGGING CHECKPOINT:**
If parsing fails:
1. Check LLM API key is valid
2. Test text extraction separately (use test script from 3.1)
3. Test LLM call separately (use test script from 3.2)
4. Check backend logs for specific error
5. Try with simpler amendment (1-2 pages)
6. Verify JSON parsing works (test with sample LLM response)

**Common Issues:**
- **LLM timeout:** Text too long, implement chunking
- **JSON parse error:** LLM didn't return valid JSON, improve prompt
- **No changes extracted:** Check prompt includes amendment text
- **Database error:** Check foreign key relationships

---

## Phase 4: Impact Mapping Engine

**[Continuing with next phase...]**

Due to length constraints, I'll create a second file with the remaining phases (4-8). Would you like me to continue?

For now, you have:
- ✅ Complete infrastructure (DB, API, Frontend)
- ✅ File upload working
- ✅ Document parsing (PDF/DOCX)
- ✅ LLM integration
- ✅ Change extraction

Next phases will cover:
- Phase 4: Impact Mapping (linking changes to systems)
- Phase 5: Instruction Generation (copy-pasteable content)
- Phase 6: UI Dashboard
- Phase 7: Progress Tracking
- Phase 8: Testing & Validation

Should I continue with Part 2 of this implementation guide?
