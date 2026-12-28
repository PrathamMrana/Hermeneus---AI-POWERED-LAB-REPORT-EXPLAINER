"""FastAPI application entry point for Hermeneus."""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import (
    APP_DESCRIPTION,
    APP_TITLE,
    APP_VERSION,
    EXPOSE_API_DOCS,
    FRONTEND_ORIGINS,
    PRIVATE_UPLOAD_DIR,
)
from app.db.database import close_db_pools, get_db_connection, run_migrations
from app.routes.auth import router as auth_router
from app.routes.dashboard import router as dashboard_router
from app.routes.explanations import router as explanations_router
from app.routes.reports import router as reports_router
from app.routes.timeline import router as timeline_router
from app.routes.upload import router as upload_router
from app.schemas.report import HealthResponse


@asynccontextmanager
async def lifespan(_app: FastAPI):
    log_level_name = os.getenv("LOG_LEVEL", "INFO").strip().upper()
    logging.basicConfig(
        level=getattr(logging, log_level_name, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    run_migrations()
    yield
    close_db_pools()


app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    docs_url="/docs" if EXPOSE_API_DOCS else None,
    redoc_url="/redoc" if EXPOSE_API_DOCS else None,
    lifespan=lifespan,
)


@app.middleware("http")
async def apply_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), microphone=(), geolocation=()",
    )
    if request.url.path.startswith(("/api/auth", "/api/reports", "/api/dashboard", "/api/ai")):
        response.headers["Cache-Control"] = "no-store, private"
        response.headers["Pragma"] = "no-cache"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get(
    "/api/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Backend health check",
)
def health_check() -> HealthResponse:
    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1").fetchone()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database health check failed.",
        ) from exc

    return HealthResponse(
        status="ok",
        service="hermeneus-backend",
        version=APP_VERSION,
    )


@app.get(
    "/api/ready",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Backend readiness check (database and private upload storage)",
)
def readiness_check() -> HealthResponse:
    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1").fetchone()
        PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        if not os.access(PRIVATE_UPLOAD_DIR, os.W_OK):
            raise OSError("PRIVATE_UPLOAD_DIR is not writable.")
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Readiness check failed.",
        ) from exc

    return HealthResponse(
        status="ok",
        service="hermeneus-backend",
        version=APP_VERSION,
    )


app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(timeline_router)
app.include_router(explanations_router)
app.include_router(upload_router)
app.include_router(reports_router)
