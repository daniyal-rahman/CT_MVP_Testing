# Demo Status

**Last Updated**: $(date)

## Demo is Running! 🎉

### Access Links

- **Frontend Home**: http://localhost:3000
- **Amendments List**: http://localhost:3000/amendments
- **Demo Amendment**: http://localhost:3000/amendments/{AMENDMENT_ID}
- **Backend API**: http://localhost:8000/docs

### Demo Data Created

- **Protocol**: ABC-123 v1.0 → v2.0
- **Status**: Analysis Complete
- **Changes**: 4 protocol changes
- **Impacts**: 11 system impacts (4 Veeva CTMS)
- **Instructions**: 4 Veeva CTMS instructions

### What to Show

1. **Home Page** (http://localhost:3000)
   - Landing page with navigation
   - System status

2. **Amendments List** (http://localhost:3000/amendments)
   - See demo amendment: "Protocol_ABC-123_Amendment_v2.0.pdf"
   - Status: "analysis_complete"

3. **Amendment Detail** (click on demo amendment)
   - **Overview Tab**: Shows processing status
   - **Changes Tab**: 4 extracted changes
   - **Impacts Tab**: System impacts (focus on Veeva CTMS)
   - **Instructions**: Ready-to-use Veeva CTMS instructions

### Story to Tell

**The Problem**: Biotech receives protocol amendment, needs to update Veeva CTMS and other systems manually.

**The Solution**: 
- Upload → Auto-parse → Impact analysis → Instructions generated
- Veeva CTMS instructions ready to copy-paste
- All systems tracked in one place

**The Value**:
- Time saved: Automated vs manual
- Accuracy: Systematic mapping
- Consistency: Standardized instructions

### Server Status

- Backend: Running on port 8000
- Frontend: Running on port 3000
- Database: PostgreSQL via Docker

### To Stop Servers

```bash
# Stop backend
pkill -f "uvicorn app.main:app"

# Stop frontend
pkill -f "next-server"

# Stop database
docker-compose down
```

