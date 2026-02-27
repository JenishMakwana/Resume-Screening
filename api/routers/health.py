"""
api/routers/health.py
──────────────────────
Simple health-check endpoint.
"""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Health Check")
async def health():
    return {
        "status":    "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service":   "AI Resume Ranker API",
    }
