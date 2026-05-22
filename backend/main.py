"""
Audit BangBang - FastAPI Main Entry
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.config import get_settings
from api.routes import cleaner, workpaper, reviewer, consultant


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    # Startup
    settings = get_settings()
    print(f"[*] {settings.app_name} v{settings.app_version} starting...")
    print(f"[*] AI Provider: {settings.ai_provider}")

    yield

    # Shutdown
    print("[*] Audit BangBang stopped")


# Create app
app = FastAPI(
    title="Audit BangBang API",
    description="Auditor's Jarvis - Professional, Sharp, Bang Bang Crisp",
    version="1.0.0",
    lifespan=lifespan
)

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(cleaner.router, prefix="/api")
app.include_router(workpaper.router, prefix="/api")
app.include_router(reviewer.router, prefix="/api")
app.include_router(consultant.router, prefix="/api")


@app.get("/")
async def root():
    """Root path"""
    return {
        "name": "Audit BangBang",
        "version": "1.0.0",
        "status": "running",
        "message": "Bang Bang Crisp!"
    }


@app.get("/health")
async def health_check():
    """Health check"""
    settings = get_settings()
    return {
        "status": "healthy",
        "version": settings.app_version,
        "ai_provider": settings.ai_provider
    }


@app.get("/api/config")
async def get_config():
    """Get current config (sensitive info masked)"""
    settings = get_settings()
    return {
        "ai_provider": settings.ai_provider,
        "max_upload_size": settings.max_upload_size,
        "allowed_extensions": settings.allowed_extensions
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
