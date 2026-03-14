"""POST /api/query — Main natural language query endpoint."""
from fastapi import APIRouter, HTTPException
import logging

from app.models.request_models import QueryRequest
from app.services import query_processor

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["query"])


@router.post("/query")
async def handle_query(request: QueryRequest):
    """Process a natural language query and return dashboard data."""
    try:
        result = await query_processor.process_query(
            user_query=request.query,
            table_name=request.table_name,
            filters=request.filters,
        )
        return result
    except Exception as e:
        logger.error(f"Query endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
