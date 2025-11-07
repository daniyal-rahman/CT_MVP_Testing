# Quick Start - E2E Testing

## Terminal Setup (4 terminals needed)

### Terminal 1: Database
```bash
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot
docker-compose up -d postgres
```

### Terminal 2: Backend (Migrations)
```bash
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend
source venv/bin/activate                    # ← ACTIVATE VENV
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### Terminal 3: Backend (Server)
```bash
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/backend
source venv/bin/activate                    # ← ACTIVATE VENV
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 4: Frontend (Server)
```bash
cd /Users/danirahman/Repos/CT_MVP_Testing/amendment-copilot/frontend
npm run dev                                  # ← NO VENV NEEDED
```

## Virtual Environment Guide

| Command Type | Directory | Venv Required? | Command to Activate |
|--------------|-----------|----------------|---------------------|
| Backend Python | `backend/` | ✅ YES | `source venv/bin/activate` |
| Frontend npm | `frontend/` | ❌ NO | N/A |
| Docker | `amendment-copilot/` | ❌ NO | N/A |
| curl/API tests | Anywhere | ❌ NO | N/A |

## How to Know Venv is Active

**Before activation**:
```bash
$ python --version
```

**After activation**:
```bash
(venv) $ python --version
```

You'll see `(venv)` at the start of your prompt!

## Test Checklist

- [ ] Docker running (`docker ps` works)
- [ ] Database container up (`docker-compose ps`)
- [ ] Migrations applied (`alembic upgrade head`)
- [ ] Backend running (http://localhost:8000/health returns 200)
- [ ] Frontend running (http://localhost:3000 shows page)
- [ ] Upload test file (PDF or DOCX)
- [ ] Parse amendment (click button, wait ~30-60s)
- [ ] Analyze impacts (click button)
- [ ] Generate instructions (click button)

## Common Issues

**"venv: command not found"**
- You're not in the backend directory
- Solution: `cd backend` first

**"No module named 'app'"**
- Venv not activated
- Solution: `source venv/bin/activate`

**"Database connection failed"**
- Docker not running
- Solution: `docker-compose up -d postgres`

**"Port already in use"**
- Another process using the port
- Solution: Kill the process or use different port

