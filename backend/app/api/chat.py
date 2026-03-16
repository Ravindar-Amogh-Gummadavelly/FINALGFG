"""POST /api/chat — Conversational follow-up endpoint."""
from fastapi import APIRouter, HTTPException
import logging
import uuid

from app.models.request_models import ChatRequest
from app.services import query_processor, context_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
async def handle_chat(request: ChatRequest):
    """Handle a conversational follow-up message."""
    try:
        # Add user message to history
        context_manager.add_message(request.conversation_id, "user", request.message)

        # Get conversation context
        history = context_manager.get_history(request.conversation_id)
        last_sql = context_manager.get_last_sql(request.conversation_id)

        # Build context-aware query
        context_hint = ""
        if last_sql:
            context_hint = f" (Previous query context: {last_sql})"

        full_query = request.message + context_hint

        # Process query
        result = await query_processor.process_query(full_query, use_chat_key=True)

        # Store the generated SQL in context
        if result.get("status") == "success" and result.get("sql_generated"):
            sql = result["sql_generated"].get("query_text", "")
            context_manager.add_message(request.conversation_id, "assistant", request.message, sql)

        return {
            "status": "success",
            "message_id": f"msg_{uuid.uuid4().hex[:8]}",
            "response": result,
            "conversation_updated": True,
        }
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
