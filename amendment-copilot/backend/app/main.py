# Purpose: FastAPI application entry point
# Critical: Proper CORS, exception handlers, route registration

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings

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
from .api.v1 import amendments, parsing, impacts, instructions

app.include_router(
    amendments.router,
    prefix=f"{settings.API_V1_PREFIX}/amendments",
    tags=["amendments"]
)

app.include_router(
    parsing.router,
    prefix=f"{settings.API_V1_PREFIX}/amendments",
    tags=["parsing"]
)

app.include_router(
    impacts.router,
    prefix=f"{settings.API_V1_PREFIX}/amendments",
    tags=["impacts"]
)

app.include_router(
    instructions.router,
    prefix=f"{settings.API_V1_PREFIX}/impacts",
    tags=["instructions"]
)


