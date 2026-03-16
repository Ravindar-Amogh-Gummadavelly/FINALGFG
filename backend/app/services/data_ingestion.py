"""CSV data ingestion — parsing, type inference, schema creation."""
import logging
import re
import io
from typing import Optional
import pandas as pd
import numpy as np

from app.services import database_service

logger = logging.getLogger(__name__)


def infer_data_types(df: pd.DataFrame) -> dict[str, str]:
    """Infer correct data types for each column."""
    type_mapping = {}

    for column in df.columns:
        series = df[column].dropna()

        if len(series) == 0:
            type_mapping[column] = "STRING"
            continue

        # Boolean check
        if series.dtype == bool or set(series.astype(str).str.lower().unique()).issubset(
            {"true", "false", "yes", "no", "0", "1"}
        ):
            type_mapping[column] = "BOOLEAN"
            continue

        # Numeric check
        if pd.api.types.is_numeric_dtype(series):
            if pd.api.types.is_integer_dtype(series):
                type_mapping[column] = "INTEGER"
            else:
                type_mapping[column] = "FLOAT"
            continue

        # Try parsing as numeric strings
        try:
            pd.to_numeric(series.head(20), errors="raise")
            type_mapping[column] = "FLOAT"
            continue
        except (ValueError, TypeError):
            pass

        # Date check
        date_patterns = [
            r"^\d{4}-\d{2}-\d{2}$",
            r"^\d{2}-\d{2}-\d{4}$",
            r"^\d{2}/\d{2}/\d{4}$",
            r"^\d{4}/\d{2}/\d{2}$",
        ]
        for pattern in date_patterns:
            match_count = series.astype(str).str.match(pattern).sum()
            if match_count / len(series) > 0.8:
                type_mapping[column] = "DATETIME"
                break

        if type_mapping.get(column) == "DATETIME":
            continue

        # Default string
        type_mapping[column] = "STRING"

    return type_mapping


def classify_semantic_metadata(df: pd.DataFrame, type_map: dict[str, str]) -> dict:
    """Classify columns into dimensions, measures, and dates."""
    dimensions = []
    measures = []
    dates = []

    for col, dtype in type_map.items():
        if dtype == "DATETIME":
            dates.append(col)
        elif dtype in ("INTEGER", "FLOAT"):
            # If very few unique values, could be a categorical int
            if dtype == "INTEGER" and df[col].nunique() < 10:
                dimensions.append(col)
            else:
                measures.append(col)
        else:
            dimensions.append(col)

    # Identify primary metric (highest numeric range)
    key_metrics = []
    if measures:
        max_range = 0
        primary = measures[0]
        for m in measures:
            r = df[m].max() - df[m].min() if pd.api.types.is_numeric_dtype(df[m]) else 0
            if r > max_range:
                max_range = r
                primary = m
        key_metrics = [primary]

    return {
        "dimensions": dimensions,
        "measures": measures,
        "dates": dates,
        "key_metrics": key_metrics,
    }


def ingest_csv(
    file_content: bytes,
    filename: str,
    table_name: Optional[str] = None,
) -> dict:
    """
    Full CSV ingestion pipeline:
    1. Parse CSV
    2. Infer types
    3. Clean data
    4. Create SQLite table
    5. Generate metadata
    Returns: {status, table_name, row_count, schema, sample_data, metadata}
    """
    try:
        # Parse CSV with encoding detection
        for encoding in ["utf-8", "latin-1", "cp1252"]:
            try:
                df = pd.read_csv(io.BytesIO(file_content), encoding=encoding)
                break
            except UnicodeDecodeError:
                continue
        else:
            return {"status": "error", "message": "Could not decode CSV file"}

        if df.empty:
            return {"status": "error", "message": "CSV file is empty"}

        # Clean column names - Enforce strict snake_case
        df.columns = [
            re.sub(r"[^\w]+", "_", col.strip().lower()).strip("_")
            if col and str(col).strip() else f"column_{i}"
            for i, col in enumerate(df.columns)
        ]

        # Remove fully empty rows/columns
        df = df.dropna(how="all").dropna(axis=1, how="all")

        # Trim string whitespace
        str_cols = df.select_dtypes(include=["object"]).columns
        for col in str_cols:
            df[col] = df[col].astype(str).str.strip()

        # Infer types
        type_map = infer_data_types(df)

        # Type conversions
        for col, dtype in type_map.items():
            if col not in df.columns:
                continue
            if dtype in ("INTEGER", "FLOAT"):
                df[col] = pd.to_numeric(df[col], errors="coerce")
            elif dtype == "DATETIME":
                df[col] = pd.to_datetime(df[col], errors="coerce").astype(str)

        # Generate table name with timestamp for uniqueness (Feature 21)
        if not table_name:
            import time
            ts = int(time.time())
            base = re.sub(r"[^\w]", "_", filename.rsplit(".", 1)[0].lower())
            table_name = f"uploaded_{base}_{ts}"

        # Create table
        database_service.create_table_from_df(df, table_name)

        # Build schema info
        schema = {
            "columns": [
                {"name": col, "type": type_map.get(col, "STRING"), "nullable": bool(df[col].isna().any())}
                for col in df.columns
            ]
        }

        # Semantic metadata
        metadata = classify_semantic_metadata(df, type_map)

        # Sample data
        sample_data = df.head(5).to_dict("records")

        return {
            "status": "success",
            "table_name": table_name,
            "row_count": len(df),
            "schema": schema,
            "sample_data": sample_data,
            "metadata": metadata,
        }

    except Exception as e:
        logger.error(f"CSV ingestion failed: {e}")
        return {"status": "error", "message": f"CSV ingestion failed: {str(e)}"}
