"""GET /api/suggestions — Query suggestion endpoint."""
from fastapi import APIRouter
import logging

from app.services import database_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["suggestions"])


@router.get("/suggestions")
async def get_suggestions():
    """Return contextual query suggestions based on available data."""
    tables = database_service.get_table_names()

    if not tables:
        return {
            "suggestions": [
                "Upload a CSV dataset to get started",
            ],
            "has_data": False,
        }

    # Get recent queries for personalized suggestions (Feature 22)
    recent = database_service.get_recent_queries(5)
    
    # Default suggestions for discovery
    default_suggestions = [
        "Show total revenue by campaign type",
        "Compare ROI across different channels",
        "Show monthly revenue trends",
        "Which target audience generates the most conversions?",
        "Analyze engagement score by customer segment",
        "Show the top 10 campaigns by revenue",
    ]
    
    # Combine (Unique recent queries + defaults)
    suggestions = list(dict.fromkeys(recent + default_suggestions))[:8]

    return {
        "suggestions": suggestions,
        "has_data": True,
        "tables": tables,
    }
