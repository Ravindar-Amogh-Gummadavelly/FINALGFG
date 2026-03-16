"""SQLite database service — connection, execution, schema introspection."""
import sqlite3
import os
import logging
import time
from typing import Optional
import pandas as pd

from config import settings

logger = logging.getLogger(__name__)

# Module-level connection cache
_connection: Optional[sqlite3.Connection] = None


def get_connection() -> sqlite3.Connection:
    """Get or create a SQLite connection."""
    global _connection
    if _connection is None:
        db_dir = os.path.dirname(settings.DATABASE_PATH)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        _connection = sqlite3.connect(settings.DATABASE_PATH, check_same_thread=False)
        _connection.row_factory = sqlite3.Row
        _connection.execute("PRAGMA journal_mode=WAL")
        _connection.execute("PRAGMA foreign_keys=ON")
        logger.info(f"Database connected: {settings.DATABASE_PATH}")
    return _connection


def close_connection():
    """Close the database connection."""
    global _connection
    if _connection:
        _connection.close()
        _connection = None
        logger.info("Database connection closed")


def log_query(query: str, table_name: str) -> None:
    """Log a user query to history for suggestions."""
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO query_history (query, table_name) VALUES (?, ?)",
            (query, table_name)
        )
        conn.commit()
    except Exception as e:
        logger.error(f"Failed to log query: {e}")


def get_recent_queries(limit: int = 5) -> list[str]:
    """Get recent unique queries from history."""
    try:
        conn = get_connection()
        cursor = conn.execute(
            "SELECT DISTINCT query FROM query_history ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        return [row[0] for row in cursor.fetchall()]
    except Exception:
        return []


def execute_query(sql: str, params: tuple = ()) -> dict:
    """
    Execute a SELECT query with safety guardrails.
    Returns: {status, data, columns, row_count, execution_time_ms}
    """
    start = time.time()
    conn = get_connection()

    try:
        cursor = conn.execute(sql, params)
        rows = cursor.fetchmany(settings.MAX_RESULT_ROWS)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []

        data = [dict(zip(columns, row)) for row in rows]
        elapsed_ms = int((time.time() - start) * 1000)

        logger.info(f"Query executed in {elapsed_ms}ms, returned {len(data)} rows")

        return {
            "status": "success",
            "data": data,
            "columns": columns,
            "row_count": len(data),
            "execution_time_ms": elapsed_ms,
        }
    except sqlite3.OperationalError as e:
        logger.error(f"SQL execution error for query [{sql}]: {e}")
        return {
            "status": "error",
            "message": f"SQL execution failed: {str(e)}",
            "data": [],
            "columns": [],
            "row_count": 0,
            "execution_time_ms": int((time.time() - start) * 1000),
        }
    except Exception as e:
        logger.error(f"Unexpected DB error: {e}")
        return {
            "status": "error",
            "message": f"Database error: {str(e)}",
            "data": [],
            "columns": [],
            "row_count": 0,
            "execution_time_ms": int((time.time() - start) * 1000),
        }


def get_table_names() -> list[str]:
    """Return all user-created table names."""
    conn = get_connection()
    cursor = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    )
    return [row[0] for row in cursor.fetchall()]


def get_table_schema(table_name: str) -> list[dict]:
    """Return column info for a table."""
    conn = get_connection()
    cursor = conn.execute(f"PRAGMA table_info([{table_name}])")
    return [
        {"name": row[1], "type": row[2], "nullable": not row[3], "primary_key": bool(row[5])}
        for row in cursor.fetchall()
    ]


def get_schema_context() -> str:
    """Build a schema description string for LLM prompts."""
    tables = get_table_names()
    if not tables:
        return "No tables available in database."

    lines = []
    for table in tables:
        schema = get_table_schema(table)
        col_defs = ", ".join([f"{c['name']} ({c['type']})" for c in schema])
        lines.append(f"Table: {table}\n  Columns: {col_defs}")

        # Get sample values for categorical columns
        conn = get_connection()
        for col in schema:
            if col["type"] in ("TEXT", "VARCHAR", "STRING"):
                try:
                    cursor = conn.execute(
                        f"SELECT DISTINCT [{col['name']}] FROM [{table}] LIMIT 10"
                    )
                    values = [str(row[0]) for row in cursor.fetchall() if row[0]]
                    if values:
                        lines.append(f"  {col['name']} values: {', '.join(values)}")
                except Exception:
                    cursor = conn.cursor()
    
    # Create query_history table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS query_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            table_name TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    logger.info("Database initialized with query_history table")

    return "\n".join(lines)


def create_table_from_df(df: pd.DataFrame, table_name: str) -> None:
    """Create or replace a SQLite table from a Pandas DataFrame."""
    conn = get_connection()
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.commit()
    logger.info(f"Table '{table_name}' created with {len(df)} rows")


def table_exists(table_name: str) -> bool:
    """Check if a table exists in the database."""
    return table_name in get_table_names()
