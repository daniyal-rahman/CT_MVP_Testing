# Amendment Copilot

A read-only clinical trial amendment orchestration tool that helps teams manage protocol amendments by automatically parsing documents, mapping changes to affected systems, and generating actionable instructions.

## Features

- **Document Upload**: Upload PDF or Word protocol amendments
- **LLM-Based Parsing**: Extract changes using GPT-5-mini
- **Impact Analysis**: Automatically map changes to affected systems (EDC, IRT, eTMF, Training, etc.)
- **Instruction Generation**: Generate copy-pasteable instructions for each system
- **Progress Tracking**: Track implementation status across all systems

## Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, Shadcn/ui, Zustand
- **Backend**: FastAPI, Python 3.13, SQLAlchemy, Alembic
- **Database**: PostgreSQL 15
- **LLM**: OpenAI GPT-5-mini
- **Document Parsing**: pypdf, python-docx

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (for PostgreSQL)

### Setup

1. **Clone and navigate to project**:
   ```bash
   cd amendment-copilot
   ```

2. **Backend setup**:
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Frontend setup**:
   ```bash
   cd frontend
   npm install
   ```

4. **Environment configuration**:
   ```bash
   # Copy .env.example to .env in backend directory
   cp .env.example backend/.env
   # Edit backend/.env and add your OPENAI_API_KEY
   ```

5. **Start database**:
   ```bash
   docker-compose up -d postgres
   ```

6. **Run migrations**:
   ```bash
   cd backend
   source venv/bin/activate
   alembic upgrade head
   ```

7. **Start backend**:
   ```bash
   cd backend
   source venv/bin/activate
   uvicorn app.main:app --reload
   ```

8. **Start frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

9. **Open application**:
   - Frontend: http://localhost:3000
   - Backend API docs: http://localhost:8000/docs

10. **Create demo data** (optional):
    ```bash
    cd backend
    source venv/bin/activate
    python scripts/create_demo_data.py --clear
    ```
    See `DEMO_GUIDE.md` for details.

## Usage Workflow

1. **Upload Amendment**: Go to `/amendments/upload` and upload a PDF or DOCX file
2. **Parse**: Click "Parse Amendment" to extract changes using LLM
3. **Analyze Impacts**: Click "Analyze Impacts" to map changes to affected systems
4. **Generate Instructions**: Click "Generate Instructions" to create actionable steps
5. **View Instructions**: Navigate to the Impacts tab to see system-specific instructions
6. **Copy & Implement**: Use the copy button to get instructions ready for pasting

## Project Structure

```
amendment-copilot/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── models/      # Database models
│   │   ├── services/    # Business logic
│   │   ├── parsers/     # Document parsers
│   │   ├── llm/         # LLM integration
│   │   ├── impact_mapping/  # Impact analysis
│   │   └── instructions/    # Instruction generation
│   └── alembic/         # Database migrations
├── frontend/             # Next.js frontend
│   ├── src/
│   │   ├── app/         # Next.js pages
│   │   ├── components/  # React components
│   │   ├── lib/         # Utilities
│   │   ├── hooks/       # Custom hooks
│   │   └── store/       # Zustand stores
└── docker-compose.yml    # PostgreSQL setup
```

## API Endpoints

- `GET /health` - Health check
- `POST /api/v1/amendments/upload` - Upload amendment
- `GET /api/v1/amendments` - List amendments
- `GET /api/v1/amendments/{id}` - Get amendment
- `POST /api/v1/amendments/{id}/parse` - Parse amendment
- `GET /api/v1/amendments/{id}/changes` - Get changes
- `POST /api/v1/amendments/{id}/analyze-impacts` - Analyze impacts
- `GET /api/v1/amendments/{id}/impacts` - Get impacts
- `POST /api/v1/impacts/{id}/generate-instruction` - Generate instruction
- `GET /api/v1/impacts/{id}/instructions` - Get instructions

## Development

See `TESTING.md` for detailed testing instructions.

## License

MIT

