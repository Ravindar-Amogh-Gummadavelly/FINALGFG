"""GET /api/datasets — Real dataset statistics from database.
   DELETE /api/datasets/{table_name} — Delete a dataset table."""
from fastapi import APIRouter, HTTPException
import logging

from app.services import database_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["datasets"])


@router.get("/datasets")
async def list_datasets():
    """Return all tables with real row counts and column counts."""
    conn = database_service.get_connection()
    tables = database_service.get_table_names()

    datasets = []
    for table in tables:
        if table == "query_history":
            continue

        try:
            # Row count
            cursor = conn.execute(f"SELECT COUNT(*) FROM [{table}]")
            row_count = cursor.fetchone()[0]

            # Column count
            schema = database_service.get_table_schema(table)
            col_count = len(schema)

            # Approximate size in KB (estimate: ~100 bytes per row per column)
            size_kb = round(row_count * col_count * 0.1, 1)
            if size_kb < 1:
                size_kb = 1.0

            datasets.append({
                "name": table,
                "rows": row_count,
                "columns": col_count,
                "size_kb": size_kb,
                "status": "Active",
            })
        except Exception as e:
            logger.warning(f"Could not get stats for table '{table}': {e}")
            datasets.append({
                "name": table,
                "rows": 0,
                "columns": 0,
                "size_kb": 0,
                "status": "Error",
            })

    return {"status": "ok", "datasets": datasets}


@router.delete("/datasets/{table_name}")
async def delete_dataset(table_name: str):
    """Drop a dataset table from the database."""
    tables = database_service.get_table_names()
    if table_name not in tables:
        raise HTTPException(status_code=404, detail=f"Table '{table_name}' not found")

    if table_name == "query_history":
        raise HTTPException(status_code=403, detail="Cannot delete system tables")

    try:
        conn = database_service.get_connection()
        conn.execute(f"DROP TABLE [{table_name}]")
        conn.commit()
        logger.info(f"Deleted table: {table_name}")
        return {"status": "ok", "message": f"Table '{table_name}' deleted"}
    except Exception as e:
        logger.error(f"Delete table error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
