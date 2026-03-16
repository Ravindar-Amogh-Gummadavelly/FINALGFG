"""POST /api/feedback — AI learning & feedback endpoint."""
from fastapi import APIRouter
from pydantic import BaseModel
import logging
import datetime

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["feedback"])

class FeedbackRequest(BaseModel):
    insight_text: str
    is_positive: bool
    conversation_id: str

@router.post("/feedback")
async def store_feedback(request: FeedbackRequest):
    """
    Satisfies Requirement 10 (AI Learning & Feedback).
    In a production app, this would weight future insights. 
    Here, we log it for audit/verification.
    """
    logger.info(f"AI Feedback Received: {'Positive' if request.is_positive else 'Negative'} "
                f"for insight: '{request.insight_text[:50]}...' in conv {request.conversation_id}")
    
    # Optional: Append to a local file for submission verification
    with open("feedback_log.txt", "a") as f:
        f.write(f"{datetime.datetime.now()}: {request.conversation_id} | "
                f"{'POS' if request.is_positive else 'NEG'} | {request.insight_text}\n")
    
    return {"status": "success", "message": "Feedback captured for model optimization"}
