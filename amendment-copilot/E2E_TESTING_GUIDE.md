# End-to-End Testing Guide

**Step-by-step instructions with exact commands and directories**

## Prerequisites Check

### 1. Verify Docker is Running
```bash
# Run anywhere
docker ps
```
**Expected**: Should show running containers (or empty list, not an error)

If Docker isn't running:
```bash
# macOS: Open Docker Desktop application
# Or start via command line (if Docker Desktop is installed)
open -a Docker
```

---

## Step 1: Start Database (Docker)

### Command Location: Project Root
```bash
# Navigate to project root
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot

# Start PostgreSQL container
docker-compose up -d postgres
```

**Expected Output**:
```
Creating network "amendment-copilot_default" ...
Creating amendment-copilot-postgres-1 ... done
```

**Verify it's running**:
```bash
# Still in: /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot
docker-compose ps
```

**Expected**: PostgreSQL container shows "Up" status

---

## Step 2: Run Database Migrations

### Command Location: Backend Directory
### Virtual Environment: backend/venv

```bash
# Navigate to backend
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend

# Activate virtual environment
source venv/bin/activate

# You should see (venv) in your prompt now

# Create initial migration
alembic revision --autogenerate -m "Initial schema"

# Apply migration
alembic upgrade head
```

**Expected Output**:
```
INFO  [alembic.runtime.migration] Running upgrade  -> <revision>, Initial schema
```

**Verify tables created**:
```bash
# Still in backend directory with venv activated
python -c "
from app.database import engine
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print('Tables created:', tables)
"
```

**Expected**: Should show: `['amendments', 'protocol_changes', 'system_impacts', 'instructions']`

---

## Step 3: Verify Environment Configuration

### Command Location: Backend Directory
### Virtual Environment: backend/venv (activate if not already)

```bash
# Make sure you're in backend with venv activated
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend
source venv/bin/activate  # If not already activated

# Check if .env file exists
ls -la .env

# If .env doesn't exist, create it from example
# (You mentioned you put OPENAI_API_KEY in .env, so it should exist)
```

**Verify API key is loaded**:
```bash
# Still in backend with venv activated
python -c "
from app.config import settings
print('OpenAI API Key:', 'SET' if settings.OPENAI_API_KEY else 'NOT SET')
print('Database URL:', settings.DATABASE_URL[:50] + '...')
"
```

**Expected**: `OpenAI API Key: SET`

---

## Step 4: Start Backend Server

### Command Location: Backend Directory
### Virtual Environment: backend/venv (activate if not already)
### Run in: Terminal 1 (keep it running)

```bash
# Make sure you're in backend with venv activated
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend
source venv/bin/activate  # If not already activated

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Keep this terminal running** - don't close it!

**Test backend is working** (in a NEW terminal):
```bash
# New terminal - no venv needed
curl http://localhost:8000/health
```

**Expected**: `{"status":"healthy","version":"1.0.0","database":"connected"}`

---

## Step 5: Start Frontend Server

### Command Location: Frontend Directory
### Virtual Environment: None (uses npm/node)
### Run in: Terminal 2 (keep it running)

```bash
# Navigate to frontend (in a NEW terminal window)
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/frontend

# No virtual environment needed - just npm
npm run dev
```

**Expected Output**:
```
  ▲ Next.js 16.0.1
  - Local:        http://localhost:3000

  ✓ Ready in 2.3s
```

**Keep this terminal running** - don't close it!

**Test frontend is working**:
- Open browser: http://localhost:3000
- Should see "Amendment Copilot" and "Backend Status: healthy"

---

## Step 6: End-to-End Test Workflow

### Test 1: Upload an Amendment

**Location**: Browser (http://localhost:3000)

1. Navigate to: http://localhost:3000/amendments/upload
2. Fill in optional metadata (or leave blank for testing)
3. Drag & drop a PDF or DOCX file (or click to select)
4. Wait for upload to complete

**Expected**: 
- Success message appears
- Redirects to `/amendments/{id}` page
- Amendment shows status: "uploaded"

**Verify in Backend** (Terminal 1 should show logs):
```
INFO:     127.0.0.1:xxxxx - "POST /api/v1/amendments/upload HTTP/1.1" 200 OK
```

**Verify in Database** (Optional - in backend venv):
```bash
# In backend directory with venv activated
python -c "
from app.database import SessionLocal
from app.models import Amendment
db = SessionLocal()
count = db.query(Amendment).count()
print(f'Amendments in database: {count}')
db.close()
"
```

---

### Test 2: Parse Amendment

**Location**: Browser (http://localhost:3000/amendments/{id})

1. On the amendment detail page
2. Click "Parse Amendment" button
3. Wait for parsing to complete (may take 30-60 seconds)

**Expected**:
- Status changes to "parsing" then "parsed"
- "Changes" tab shows extracted changes
- Number of changes displayed

**Monitor in Backend** (Terminal 1):
```
INFO:     Starting parse for amendment <id>
INFO:     Successfully parsed amendment <id>: X changes
```

**Verify Parsing**:
- Click "Changes" tab
- Should see list of extracted changes with:
  - Change type (inclusion_criteria, etc.)
  - Severity (critical, moderate, minor)
  - Description
  - Old/New text (if available)

---

### Test 3: Analyze Impacts

**Location**: Browser (same amendment detail page)

1. After parsing completes
2. Click "Analyze Impacts" button
3. Wait for analysis to complete

**Expected**:
- Status changes to "analysis_complete"
- "Impacts" tab shows system impacts
- Multiple systems listed (EDC, IRT, eTMF, etc.)

**Verify Impacts**:
- Click "Impacts" tab
- Should see cards for each affected system:
  - System name (EDC System, IRT System, etc.)
  - Severity badge
  - Description
  - Estimated hours

---

### Test 4: Generate Instructions

**Location**: Browser (same amendment detail page)

1. After impact analysis completes
2. Click "Generate Instructions" button
3. Wait for generation to complete

**Expected**:
- Instructions generated for each impact
- Can view instructions per system

**Verify Instructions** (via API):
```bash
# New terminal - no venv needed
# Get impact ID from browser (or list all impacts first)
curl http://localhost:8000/api/v1/amendments/{amendment_id}/impacts

# Then get instructions for an impact
curl http://localhost:8000/api/v1/impacts/{impact_id}/instructions
```

**Expected**: JSON with instruction text and copy-pasteable content

---

## Step 7: API Testing (Optional)

### Test API Endpoints Directly

**Location**: Any terminal (no venv needed)

```bash
# Health check
curl http://localhost:8000/health

# List amendments
curl http://localhost:8000/api/v1/amendments

# Get specific amendment (replace {id} with actual ID)
curl http://localhost:8000/api/v1/amendments/{id}

# Get changes
curl http://localhost:8000/api/v1/amendments/{id}/changes

# Get impacts
curl http://localhost:8000/api/v1/amendments/{id}/impacts
```

---

## Troubleshooting

### Issue: "Docker daemon not running"
**Solution**: Start Docker Desktop application

### Issue: "role 'amendment_user' does not exist"
**Solution**: 
```bash
# Stop and remove existing container
docker-compose down -v

# Start fresh
docker-compose up -d postgres
```

### Issue: "Port 8000 already in use"
**Solution**: 
```bash
# Find what's using port 8000
lsof -i :8000

# Or use different port
uvicorn app.main:app --reload --port 8001
```

### Issue: "Port 3000 already in use"
**Solution**:
```bash
# Find what's using port 3000
lsof -i :3000

# Or use different port
PORT=3001 npm run dev
```

### Issue: "Module not found" errors
**Solution**:
```bash
# Backend: Reinstall dependencies
cd backend
source venv/bin/activate
pip install -r requirements.txt

# Frontend: Reinstall dependencies
cd frontend
npm install
```

### Issue: "OpenAI API error"
**Solution**:
- Check `.env` file has `OPENAI_API_KEY=sk-...`
- Verify key is valid
- Check API key has credits/quota

---

## Quick Reference: Directory & Venv Guide

| Command | Directory | Venv | Notes |
|---------|-----------|------|-------|
| `docker-compose up -d` | `amendment-copilot/` | None | Project root |
| `alembic upgrade head` | `amendment-copilot/backend/` | `backend/venv` | Must activate venv |
| `uvicorn app.main:app` | `amendment-copilot/backend/` | `backend/venv` | Must activate venv |
| `npm run dev` | `amendment-copilot/frontend/` | None | No venv needed |
| `curl` commands | Anywhere | None | No venv needed |
| Python test scripts | `amendment-copilot/backend/` | `backend/venv` | Must activate venv |

---

## Complete Command Sequence (Copy-Paste Ready)

```bash
# ============================================
# TERMINAL 1: Database Setup
# ============================================
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot
docker-compose up -d postgres

# Wait 5 seconds for DB to start
sleep 5

# ============================================
# TERMINAL 2: Backend Setup & Migration
# ============================================
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend
source venv/bin/activate
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head

# ============================================
# TERMINAL 3: Start Backend Server
# ============================================
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# ============================================
# TERMINAL 4: Start Frontend Server
# ============================================
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/frontend
npm run dev

# ============================================
# Browser: Test Application
# ============================================
# Open: http://localhost:3000
# Navigate to: http://localhost:3000/amendments/upload
# Upload a test PDF/DOCX file
```

---

## Summary

- **Backend commands**: Always in `backend/` directory, always with `venv` activated
- **Frontend commands**: Always in `frontend/` directory, no venv needed
- **Docker commands**: In project root, no venv needed
- **API testing**: Anywhere, no venv needed

**Virtual Environment Activation**:
```bash
# Backend venv
cd backend
source venv/bin/activate
# You'll see (venv) in prompt

# To deactivate later
deactivate
```

