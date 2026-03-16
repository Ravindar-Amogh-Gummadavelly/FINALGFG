"""AI insight generation — statistical analysis + Gemini narrative."""
import os
import logging
from typing import Any
import pandas as pd
import numpy as np

from app.services import llm_service

logger = logging.getLogger(__name__)

# PROMPT MANAGEMENT
PROMPT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts")

def load_prompt(filename: str) -> str:
    path = os.path.join(PROMPT_DIR, filename)
    with open(path, "r") as f:
        return f.read()

INSIGHTS_PROMPT = load_prompt("insights_generator.txt")


async def generate_insights(df: pd.DataFrame, user_query: str, use_chat_key: bool = False) -> list[dict]:
    """
    Generate insights from query results.
    Combines statistical analysis with AI-generated narrative.
    Returns list of {type, text, icon, confidence}.
    """
    if df.empty:
        return [{"type": "info", "text": "No data returned for this query.", "icon": "ℹ️", "confidence": 1.0}]

    insights = []

    # Step 1: Statistical insights
    insights.extend(_statistical_insights(df))

    # Step 2: AI-generated narrative insights
    ai_insights = await _ai_insights(df, user_query, use_chat_key=use_chat_key)
    insights.extend(ai_insights)

    return insights[:6]  # Cap at 6 insights


def _statistical_insights(df: pd.DataFrame) -> list[dict]:
    """Generate rule-based statistical insights."""
    insights = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    for col in numeric_cols[:3]:  # Top 3 numeric columns
        series = df[col].dropna()
        if len(series) == 0:
            continue

        mean_val = series.mean()
        max_val = series.max()
        min_val = series.min()
        std_val = series.std() if len(series) > 1 else 0

        # Top performer
        if len(df) > 1:
            max_idx = series.idxmax()
            first_col = df.columns[0]
            top_label = df.loc[max_idx, first_col] if first_col != col else f"Row {max_idx}"
            insights.append({
                "type": "top_performer",
                "text": f"Top performer for {col}: {top_label} with {_fmt(max_val)}",
                "icon": "🏆",
                "confidence": 0.95,
            })

        # Anomaly detection (>2 std deviations)
        if std_val > 0 and len(series) > 2:
            anomalies = series[abs(series - mean_val) > 2 * std_val]
            if len(anomalies) > 0:
                insights.append({
                    "type": "anomaly",
                    "text": f"{len(anomalies)} anomalous value(s) detected in {col} (>2σ from mean of {_fmt(mean_val)})",
                    "icon": "⚠️",
                    "confidence": 0.85,
                })

        # Range insight
        if max_val != min_val:
            spread = ((max_val - min_val) / mean_val * 100) if mean_val != 0 else 0
            if spread > 100:
                insights.append({
                    "type": "spread",
                    "text": f"{col} varies significantly: {_fmt(min_val)} to {_fmt(max_val)} ({spread:.0f}% spread)",
                    "icon": "📊",
                    "confidence": 0.88,
                })

    return insights


async def _ai_insights(df: pd.DataFrame, user_query: str, use_chat_key: bool = False) -> list[dict]:
    """Generate AI-powered narrative insights via Gemini."""
    if not llm_service.is_configured():
        return [{
            "type": "observation",
            "text": "Configure GOOGLE_API_KEY to enable AI-powered insights.",
            "icon": "🔑",
            "confidence": 1.0,
        }]

    # Build summary for the LLM
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    stats_summary = []
    for col in numeric_cols[:5]:
        s = df[col].dropna()
        stats_summary.append(f"{col}: mean={_fmt(s.mean())}, median={_fmt(s.median())}, min={_fmt(s.min())}, max={_fmt(s.max())}")

    data_preview = df.head(10).to_string(index=False)

    prompt = INSIGHTS_PROMPT.format(
        user_query=user_query,
        row_count=len(df),
        columns=', '.join(df.columns.tolist()),
        stats_summary='; '.join(stats_summary),
        data_preview=data_preview
    )

    response = await llm_service.generate_insights(prompt, use_chat_key=use_chat_key)
    if not response:
        return []

    # Parse response into structured insights
    parsed = []
    icon_map = {"TREND": "📈", "COMPARISON": "⚖️", "RECOMMENDATION": "💡", "ANOMALY": "⚠️", "OBSERVATION": "🔍"}

    for line in response.strip().split("\n"):
        line = line.strip()
        if not line or not line[0].isdigit():
            continue

        # Extract type tag if present
        insight_type = "observation"
        icon = "💡"
        for tag, tag_icon in icon_map.items():
            if f"[{tag}]" in line.upper():
                insight_type = tag.lower()
                icon = tag_icon
                line = line.replace(f"[{tag}]", "").replace(f"[{tag.lower()}]", "")
                break

        # Clean up the line
        text = line.lstrip("0123456789.)-: ").strip()
        if text:
            parsed.append({
                "type": insight_type,
                "text": text,
                "icon": icon,
                "confidence": 0.82,
            })

    return parsed[:3]


def _fmt(value: Any) -> str:
    """Format a number for display."""
    if isinstance(value, float):
        if abs(value) >= 1_000_000:
            return f"₹{value / 1_000_000:.1f}M"
        if abs(value) >= 1_000:
            return f"₹{value / 1_000:.1f}K"
        return f"{value:.2f}"
    return str(value)
