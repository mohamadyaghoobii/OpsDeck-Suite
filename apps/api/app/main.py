from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.settings import settings

app = FastAPI(title=settings.app_name, version=settings.api_version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name, "version": settings.api_version}

@app.get("/ready")
def ready():
    return {
        "status": "ready",
        "environment": settings.environment,
        "ai_provider": settings.ai_provider,
    }

app.include_router(router)
