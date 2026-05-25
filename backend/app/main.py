"""JARVIS v1 — FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers.auth import router as auth_router, onboarding_router
from app.routers.briefings import router as briefings_router, checkin_router
from app.routers.leads import router as leads_router
from app.routers.tasks import router as tasks_router
from app.routers.websocket import router as ws_router

app = FastAPI(
    title="JARVIS v1",
    description="Household Operating System — voice-first, local-first.",
    version="1.0.0",
)

# CORS — allow local React dev server and MacBook browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API versioned routes
PREFIX = settings.API_V1_PREFIX
app.include_router(auth_router, prefix=PREFIX)
app.include_router(onboarding_router, prefix=PREFIX)
app.include_router(briefings_router, prefix=PREFIX)
app.include_router(checkin_router, prefix=PREFIX)
app.include_router(leads_router, prefix=PREFIX)
app.include_router(tasks_router, prefix=PREFIX)

# WebSocket (no version prefix — clients connect directly)
app.include_router(ws_router)


@app.get("/health")
def health_check():
    return {"status": "operational", "system": "JARVIS v1"}


@app.get("/")
def root():
    return {
        "message": "JARVIS online. Good morning.",
        "docs": "/docs",
        "api": settings.API_V1_PREFIX,
    }
