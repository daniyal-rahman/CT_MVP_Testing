# Testing Guide

## Prerequisites

1. **Docker must be running** for database tests
2. **OpenAI API key** must be set in `.env` file
3. **Backend dependencies** installed: `cd backend && source venv/bin/activate && pip install -r requirements.txt`
4. **Frontend dependencies** installed: `cd frontend && npm install`

## Test Results Summary

### ✅ Phase 1: Infrastructure Setup
- **Environment Setup**: All imports successful
- **Database Configuration**: Config and database modules import correctly
- **API Structure**: FastAPI app imports and routes registered
- **Frontend-Backend Connection**: API client compiles, frontend builds successfully

### ✅ Phase 2: Amendment Upload & Storage
- **Database Models**: All 5 models import successfully
- **File Upload**: Service and endpoints implemented
- **Frontend Upload**: Component created, builds successfully

### ✅ Phase 3: LLM-Based Protocol Parsing
- **Document Parsers**: PDF and DOCX parsers implemented
- **LLM Integration**: GPT-5-mini provider configured with reasoning_effort and verbosity
- **Parsing Service**: Full orchestration service implemented

## Running Tests

### 1. Test All Imports
```bash
cd backend
source venv/bin/activate
python test_imports.py
```
**Expected**: All imports successful ✅

### 2. Start Database (Docker)
```bash
cd amendment-copilot
docker-compose up -d postgres
```

### 3. Run Database Migrations
```bash
cd backend
source venv/bin/activate
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### 4. Start Backend Server
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```
**Expected**: Server starts on http://localhost:8000

### 5. Test Health Check
```bash
curl http://localhost:8000/health
```
**Expected**: `{"status":"healthy","version":"1.0.0","database":"connected"}`

### 6. Start Frontend Server
```bash
cd frontend
npm run dev
```
**Expected**: Server starts on http://localhost:3000

### 7. Test Frontend-Backend Connection
- Open http://localhost:3000
- Should show "Backend Status: healthy"

### 8. Test File Upload
- Navigate to http://localhost:3000/amendments/upload
- Upload a test PDF or DOCX file
- Should see success message

### 9. Test Parsing (requires API key)
```bash
# First upload an amendment, get the ID
# Then parse it:
curl -X POST http://localhost:8000/api/v1/amendments/{amendment_id}/parse

# Get changes:
curl http://localhost:8000/api/v1/amendments/{amendment_id}/changes
```

## Known Issues

1. **Database Migration**: Requires Docker to be running. Migration cannot be created/tested until Docker is started.
2. **Backend Server**: Can be started but will fail database operations until Docker is running.
3. **Full E2E Test**: Requires both Docker and OpenAI API key to be configured.

## Next Steps for Full Testing

1. Start Docker: `docker-compose up -d`
2. Run migrations: `alembic upgrade head`
3. Test upload endpoint with actual file
4. Test parsing with actual amendment document
5. Verify changes are saved to database

