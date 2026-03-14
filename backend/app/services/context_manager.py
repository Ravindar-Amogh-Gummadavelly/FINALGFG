"""Conversation context manager — tracks conversation history."""
import logging
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# In-memory conversation store
_conversations: dict[str, dict] = {}


def get_conversation(conversation_id: str) -> dict:
    """Get or create a conversation context."""
    if conversation_id not in _conversations:
        _conversations[conversation_id] = {
            "id": conversation_id,
            "messages": [],
            "last_sql": None,
            "last_table": None,
            "created_at": datetime.utcnow().isoformat(),
        }
    return _conversations[conversation_id]


def add_message(conversation_id: str, role: str, content: str, sql: str = None) -> None:
    """Add a message to conversation history."""
    conv = get_conversation(conversation_id)
    conv["messages"].append({
        "role": role,
        "content": content,
        "sql": sql,
        "timestamp": datetime.utcnow().isoformat(),
    })

    if sql:
        conv["last_sql"] = sql

    # Keep only last 20 messages
    if len(conv["messages"]) > 20:
        conv["messages"] = conv["messages"][-20:]


def get_history(conversation_id: str, max_messages: int = 10) -> list[dict]:
    """Get recent conversation history."""
    conv = get_conversation(conversation_id)
    return conv["messages"][-max_messages:]


def get_last_sql(conversation_id: str) -> Optional[str]:
    """Get the last SQL query from a conversation."""
    conv = get_conversation(conversation_id)
    return conv.get("last_sql")


def clear_conversation(conversation_id: str) -> None:
    """Clear a conversation's history."""
    if conversation_id in _conversations:
        del _conversations[conversation_id]
