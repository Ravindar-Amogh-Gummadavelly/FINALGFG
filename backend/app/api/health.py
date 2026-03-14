"""GET /api/health — Health check endpoint."""
from fastapi import APIRouter
import logging

from app.services import database_service, llm_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
async def health_check():
    """Return application health status."""
    tables = database_service.get_table_names()

    return {
        "status": "ok",
        "version": "1.0.0",
        "database": "connected",
        "tables": tables,
        "table_count": len(tables),
        "gemini_configured": llm_service.is_configured(),
    }
