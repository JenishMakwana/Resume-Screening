"""
api/main.py
────────────
FastAPI application entry point.
Run with:  uvicorn api.main:app --reload --port 8000
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import health, rank

# ─────────────────────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# LIFESPAN  (startup / shutdown hooks)
# ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 AI Resume Ranker API starting up...")
    yield
    logger.info("🛑 AI Resume Ranker API shutting down...")


# ─────────────────────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title       = "AI Resume Ranker API",
    description = """
Rank and screen job candidates automatically using AI.

## Endpoints
- **POST /rank** — Upload resumes + JD fields → get ranked candidates with scores & insights
- **GET  /health** — Service health check

## How it works
1. Parse resumes using Docling
2. Match skills using fuzzy + alias matching
3. Score candidates (required skills 60%, preferred 25%, education 15%)
4. Generate AI recruiter report via Gemini 2.5 Flash
""",
    version     = "1.0.0",
    lifespan    = lifespan,
    docs_url    = "/docs",
    redoc_url   = "/redoc",
)


# ─────────────────────────────────────────────────────────────
# MIDDLEWARE
# ─────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],   # tighten in production
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)


# ─────────────────────────────────────────────────────────────
# ROUTERS
# ─────────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(rank.router, prefix="/api")


# ─────────────────────────────────────────────────────────────
# ROOT
# ─────────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def root():
    return {
        "service": "AI Resume Ranker API",
        "docs":    "/docs",
        "health":  "/health",
        "rank":    "POST /api/rank",
    }
