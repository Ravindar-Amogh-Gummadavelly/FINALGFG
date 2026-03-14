"""Pydantic response schemas for API endpoints."""
from pydantic import BaseModel, Field
from typing import Optional, Any


class QueryMetadata(BaseModel):
    original_query: str
    intent: str = "unknown"
    confidence: float = 0.0
    tables_referenced: list[str] = []
    execution_time_ms: int = 0


class SummaryStats(BaseModel):
    sum: Optional[float] = None
    avg: Optional[float] = None
    min: Optional[float] = None
    max: Optional[float] = None
    count: Optional[int] = None


class DataResults(BaseModel):
    rows: list[dict[str, Any]] = []
    columns: list[str] = []
    row_count: int = 0
    column_types: dict[str, str] = {}
    summary_stats: dict[str, dict[str, Any]] = {}


class SQLGenerated(BaseModel):
    query_text: str = ""
    tables_referenced: list[str] = []


class ChartConfig(BaseModel):
    type: str = "table_view"
    data: list[dict[str, Any]] = []
    config: dict[str, Any] = {}
    colors: list[str] = ["#00509D", "#FDC500", "#003F88", "#FFD500", "#00296B"]
    responsive: bool = True


class InsightItem(BaseModel):
    type: str = "observation"
    text: str = ""
    icon: str = "💡"
    confidence: float = 0.8


class QueryResponse(BaseModel):
    status: str = "success"
    query_metadata: QueryMetadata
    data_results: DataResults
    sql_generated: SQLGenerated
    chart_config: ChartConfig
    insights: list[InsightItem] = []
    suggestions: list[str] = []
    generation_time_ms: int = 0


class ErrorResponse(BaseModel):
    status: str = "error"
    message: str
    suggestion: Optional[str] = None
    debug_info: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "1.0.0"
    database: str = "connected"
    tables: list[str] = []
    gemini_configured: bool = False
