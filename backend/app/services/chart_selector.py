"""Chart selection engine — 12-rule system based on data shape analysis."""
import logging
from typing import Any
import pandas as pd

logger = logging.getLogger(__name__)

# The mandatory color palette
CHART_COLORS = [
    "#00509D",  # Sky Blue
    "#FDC500",  # Bright Gold
    "#003F88",  # Ocean Blue
    "#FFD500",  # Rich Gold
    "#00296B",  # Deep Navy
    "#10B981",  # Success Green
    "#EF4444",  # Danger Red
    "#F59E0B",  # Warning Amber
]


def classify_columns(df: pd.DataFrame) -> dict:
    """Classify each column as dimension, measure, or date."""
    result = {"dimensions": [], "measures": [], "dates": [], "booleans": []}

    for col in df.columns:
        series = df[col].dropna()
        if len(series) == 0:
            result["dimensions"].append(col)
            continue

        # Check date
        col_lower = col.lower()
        if col_lower in ("date", "datetime", "timestamp", "created_at", "updated_at", "month", "year"):
            result["dates"].append(col)
            continue

        if pd.api.types.is_datetime64_any_dtype(series):
            result["dates"].append(col)
            continue

        # Check numeric
        if pd.api.types.is_numeric_dtype(series):
            # If very low cardinality, treat as dimension (e.g. boolean-like)
            if series.nunique() <= 2 and set(series.unique()).issubset({0, 1}):
                result["booleans"].append(col)
            else:
                result["measures"].append(col)
            continue

        # Check if string looks like a date
        try:
            pd.to_datetime(series.head(5), infer_datetime_format=True)
            result["dates"].append(col)
            continue
        except (ValueError, TypeError):
            pass

        result["dimensions"].append(col)

    return result


def select_chart(df: pd.DataFrame) -> dict:
    """
    Apply 12-rule chart selection engine.
    Returns: {type, data, config, colors, responsive}
    """
    if df.empty:
        return _make_config("table_view", df, {})

    cols = classify_columns(df)
    num_cols = len(df.columns)
    num_rows = len(df)
    dimensions = cols["dimensions"]
    measures = cols["measures"]
    dates = cols["dates"]

    data = df.to_dict("records")

    # Rule 1: Single Numeric Column → KPI Card
    if num_cols == 1 and len(measures) == 1:
        value = df[measures[0]].iloc[0]
        return _make_config("kpi_card", data, {
            "metric_name": measures[0],
            "value": value,
        })

    # Rule 2: Date + Single Metric → Line or Area Chart
    if len(dates) >= 1 and len(measures) == 1 and len(dimensions) == 0:
        # Use Area Chart for larger time-series data (>20 rows) for a more premium look
        chart_type = "area_chart" if num_rows > 20 else "line_chart"
        return _make_config(chart_type, data, {
            "xKey": dates[0],
            "yKeys": measures,
            "layout": "horizontal",
        })

    # Rule 3: Date + Multiple Metrics (≤3) → Multi-Line Chart
    if len(dates) >= 1 and 1 < len(measures) <= 3 and len(dimensions) == 0:
        return _make_config("multi_line", data, {
            "xKey": dates[0],
            "yKeys": measures,
            "layout": "horizontal",
        })

    # Rule 9: Date + Categorical Breakdown (≤10 categories) → Multi-Line
    if len(dates) >= 1 and len(dimensions) > 0:
        dim = dimensions[0]
        cardinality = df[dim].nunique()
        if cardinality <= 10:
            return _make_config("multi_line", data, {
                "xKey": dates[0],
                "yKeys": measures[:1] if measures else [df.columns[-1]],
                "groupKey": dim,
                "layout": "horizontal",
            })

    # Rule 4: Single Dimension + Single Metric (cardinality ≤5) → Pie Chart
    if len(dimensions) == 1 and len(measures) >= 1 and len(dates) == 0:
        cardinality = df[dimensions[0]].nunique()

        if cardinality <= 5:
            return _make_config("pie_chart", data, {
                "nameKey": dimensions[0],
                "valueKey": measures[0],
            })

        # Rule 5: Cardinality 6-30 → Horizontal Bar
        if 5 < cardinality <= 30:
            return _make_config("horizontal_bar", data, {
                "xKey": measures[0],
                "yKey": dimensions[0],
                "layout": "vertical",
                "barSize": 30,
            })

        # Rule 6: Cardinality >30 → Table View
        if cardinality > 30:
            return _make_config("table_view", data, {})

    # Rule 7: Two Dimensions + One Metric (both low cardinality) → Grouped Bar
    if len(dimensions) == 2 and len(measures) >= 1:
        card1 = df[dimensions[0]].nunique()
        card2 = df[dimensions[1]].nunique()

        if card1 < 30 and card2 < 30:
            # Rule 8: Both high cardinality → Heatmap
            if card1 > 5 and card2 > 5:
                return _make_config("heatmap", data, {
                    "xKey": dimensions[0],
                    "yKey": dimensions[1],
                    "valueKey": measures[0],
                })
            else:
                return _make_config("grouped_bar", data, {
                    "xKey": dimensions[0],
                    "groupKey": dimensions[1],
                    "valueKey": measures[0],
                    "barSize": 30,
                })

    # Rule 10: Single Numeric, not time-series → Histogram
    if num_cols == 1 and len(measures) == 1 and len(dates) == 0:
        return _make_config("histogram", data, {
            "valueKey": measures[0],
            "bins": min(30, max(10, num_rows // 5)),
        })

    # Rule 11: Two Numeric Columns → Scatter Plot
    if len(measures) == 2 and len(dimensions) == 0 and len(dates) == 0:
        return _make_config("scatter_plot", data, {
            "xKey": measures[0],
            "yKey": measures[1],
        })

    # Rule 12: Complex multi-dimensional (5+ columns) → Table View
    if num_cols > 5:
        return _make_config("table_view", data, {})

    # Default: Bar Chart
    if dimensions and measures:
        return _make_config("bar_chart", data, {
            "xKey": dimensions[0],
            "yKeys": measures[:3],
            "barSize": 40,
        })

    return _make_config("table_view", data, {})


def _make_config(chart_type: str, data: list[dict], config: dict) -> dict:
    """Build a standardized chart config object."""
    return {
        "type": chart_type,
        "data": data,
        "config": config,
        "colors": CHART_COLORS,
        "responsive": True,
    }
