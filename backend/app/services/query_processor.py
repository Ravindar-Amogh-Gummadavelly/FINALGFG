"""Main query orchestration — ties together all services."""
import time
import logging
import math
import pandas as pd
import numpy as np

from app.services import sql_generator, database_service, chart_selector, insight_generator
from typing import Optional, Any
from app.models.response_models import (
    QueryResponse, QueryMetadata, DataResults, SQLGenerated,
    ChartConfig, InsightItem, ErrorResponse,
)

logger = logging.getLogger(__name__)

def _sanitize_value(v):
    """Replace NaN/Inf with None and convert NumPy types for JSON serialization."""
    if isinstance(v, (np.integer, np.floating)):
        return v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v


def _sanitize_recursive(data: Any) -> Any:
    """Recursively clean NaN/Inf and NumPy types from any object."""
    if isinstance(data, dict):
        return {k: _sanitize_recursive(v) for k, v in data.items()}
    if isinstance(data, list):
        return [_sanitize_recursive(v) for v in data]
    return _sanitize_value(data)


async def process_query(user_query: str, table_name: str = None, filters: dict = None, use_chat_key: bool = False) -> QueryResponse:
    """
    Full 10-stage pipeline:
    1. Validate input
    2. Generate SQL
    3. Execute query
    4. Select chart
    5. Generate insights
    6. Compose response
    """
    start = time.time()

    # Stage 1-2: Validate and check tables
    tables = database_service.get_table_names()
    if not tables:
        return ErrorResponse(
            message="No data tables found. Please upload a CSV dataset first.",
            suggestion="Use the upload feature to add a CSV file.",
        ).model_dump()

    # Stage 4: Generate SQL
    sql_result = await sql_generator.generate_sql(user_query, table_name, use_chat_key=use_chat_key)
    if sql_result["status"] == "error":
        return ErrorResponse(
            message=sql_result["error"],
            suggestion="Try rephrasing your question or check available columns.",
            debug_info=sql_result.get("sql", ""),
        ).model_dump()

    sql = sql_result["sql"]
    
    # Log query for suggestions (Feature 22)
    database_service.log_query(user_query, table_name)

    # Stage 5: Execute SQL
    exec_result = database_service.execute_query(sql)
    if exec_result["status"] == "error":
        return ErrorResponse(
            message=exec_result["message"],
            suggestion="The generated SQL may have referenced invalid columns. Please try a different question.",
            debug_info=sql,
        ).model_dump()

    data = exec_result["data"]
    columns = exec_result["columns"]

    if not data:
        return ErrorResponse(
            message="The query executed successfully but returned no results.",
            suggestion="The requested data doesn't exist in the database. Try broader criteria.",
            debug_info=sql,
        ).model_dump()

    # Convert to DataFrame for analysis
    df = pd.DataFrame(data)

    # Stage 6: Chart selection
    chart_config = chart_selector.select_chart(df)

    # Stage 7: Generate insights
    insights_raw = await insight_generator.generate_insights(df, user_query, use_chat_key=use_chat_key)

    # Compute summary stats for numeric columns
    summary_stats = {}
    for col in df.select_dtypes(include=[np.number]).columns:
        s = df[col].dropna()
        summary_stats[col] = {
            "sum": round(float(s.sum()), 2) if len(s) > 0 else None,
            "avg": round(float(s.mean()), 2) if len(s) > 0 else None,
            "min": round(float(s.min()), 2) if len(s) > 0 else None,
            "max": round(float(s.max()), 2) if len(s) > 0 else None,
            "count": int(s.count()),
        }

    elapsed_ms = int((time.time() - start) * 1000)

    # Generate follow-up suggestions
    suggestions = _generate_suggestions(user_query, columns)

    # Stage 8: Compose response
    response = QueryResponse(
        status="success",
        query_metadata=QueryMetadata(
            original_query=user_query,
            intent="data_analysis",
            confidence=sql_result.get("confidence", 0.9),
            tables_referenced=tables[:3],
            execution_time_ms=elapsed_ms,
        ),
        data_results=DataResults(
            rows=_sanitize_recursive(data),
            columns=columns,
            row_count=len(data),
            column_types={col: str(df[col].dtype) for col in df.columns},
            summary_stats=_sanitize_recursive(summary_stats),
        ),
        sql_generated=SQLGenerated(
            query_text=sql,
            tables_referenced=tables[:3],
        ),
        chart_config=ChartConfig(
            type=chart_config["type"],
            data=_sanitize_recursive(chart_config.get("data", [])),
            config=_sanitize_recursive(chart_config.get("config", {})),
            colors=chart_config.get("colors", ["#00509D", "#FDC500"]),
            responsive=True,
        ),
        insights=[InsightItem(**i) for i in _sanitize_recursive(insights_raw)],
        suggestions=suggestions,
        generation_time_ms=elapsed_ms,
    )

    return response


def _generate_suggestions(query: str, columns: list[str]) -> list[str]:
    """Generate follow-up query suggestions based on the current query context."""
    suggestions = []
    query_lower = query.lower()

    if "revenue" in query_lower:
        suggestions.append("Break this down by month")
        suggestions.append("Compare across different channels")
    elif "roi" in query_lower:
        suggestions.append("Show the correlation between ROI and acquisition cost")
        suggestions.append("Compare ROI by campaign type")
    elif "conversion" in query_lower:
        suggestions.append("Show conversion trends over time")
        suggestions.append("Compare conversion rates by audience segment")

    # Always add some generic suggestions
    generic = [
        "Show monthly trends",
        "Compare by campaign type",
        "Identify top performing channels",
        "Analyze by customer segment",
    ]
    for g in generic:
        if len(suggestions) < 4 and g not in suggestions:
            suggestions.append(g)

    return suggestions[:4]
