"""Pydantic request schemas for API endpoints."""
from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    """Request body for POST /api/query."""
    query: str = Field(..., min_length=1, max_length=1000, description="Natural language query")
    table_name: Optional[str] = Field(None, description="Target table name")
    filters: Optional[dict] = Field(default_factory=dict, description="Active filters")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")


class ChatRequest(BaseModel):
    """Request body for POST /api/chat."""
    message: str = Field(..., min_length=1, max_length=1000)
    conversation_id: str = Field(..., description="Conversation ID")
    context: Optional[dict] = Field(default_factory=dict, description="Previous context")


class ExportRequest(BaseModel):
    """Request body for POST /api/export."""
    data: list[dict] = Field(..., description="Data rows to export")
    format: str = Field("csv", description="Export format: csv, json")
    filename: Optional[str] = Field("export", description="Output filename")


class UploadResponse(BaseModel):
    """Response for CSV upload."""
    status: str
    table_name: str
    row_count: int
    schema: dict
    sample_data: list[dict]
    metadata: dict
