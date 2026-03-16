"""GET /api/analytics — Real system analytics from query_history."""
from fastapi import APIRouter
import logging

from app.services import database_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/analytics")
async def get_analytics():
    """Return real usage metrics from the database."""
    conn = database_service.get_connection()

    try:
        # Total queries run
        cursor = conn.execute("SELECT COUNT(*) FROM query_history")
        total_queries = cursor.fetchone()[0] or 0

        # Recent queries (last 10)
        cursor = conn.execute(
            "SELECT query, table_name, timestamp FROM query_history ORDER BY timestamp DESC LIMIT 10"
        )
        recent_queries = [
            {"query": row[0], "table": row[1], "timestamp": row[2]}
            for row in cursor.fetchall()
        ]

        # Query volume by day (last 30 days)
        cursor = conn.execute("""
            SELECT DATE(timestamp) as day, COUNT(*) as count
            FROM query_history
            WHERE timestamp >= DATE('now', '-30 days')
            GROUP BY DATE(timestamp)
            ORDER BY day ASC
        """)
        daily_volume = [{"day": row[0], "count": row[1]} for row in cursor.fetchall()]

        # Top 5 most frequent queries
        cursor = conn.execute("""
            SELECT query, COUNT(*) as count
            FROM query_history
            GROUP BY query
            ORDER BY count DESC
            LIMIT 5
        """)
        top_queries = [{"query": row[0][:60], "count": row[1]} for row in cursor.fetchall()]

        # Total tables
        tables = database_service.get_table_names()
        non_system_tables = [t for t in tables if t != "query_history"]

        # Total rows across all tables
        total_rows = 0
        for table in non_system_tables:
            try:
                cursor = conn.execute(f"SELECT COUNT(*) FROM [{table}]")
                total_rows += cursor.fetchone()[0]
            except Exception:
                pass

        return {
            "status": "ok",
            "total_queries": total_queries,
            "total_datasets": len(non_system_tables),
            "total_rows": total_rows,
            "recent_queries": recent_queries,
            "daily_volume": daily_volume,
            "top_queries": top_queries,
        }
    except Exception as e:
        logger.error(f"Analytics endpoint error: {e}")
        return {
            "status": "ok",
            "total_queries": 0,
            "total_datasets": 0,
            "total_rows": 0,
            "recent_queries": [],
            "daily_volume": [],
            "top_queries": [],
        }
