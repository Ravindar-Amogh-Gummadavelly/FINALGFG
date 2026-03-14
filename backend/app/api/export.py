"""POST /api/export — Data export endpoint."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
import logging

from app.models.request_models import ExportRequest
from app.services import export_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["export"])


@router.post("/export")
async def handle_export(request: ExportRequest):
    """Export data in the requested format."""
    try:
        if request.format == "csv":
            content = export_service.export_csv(request.data, request.filename)
            return Response(
                content=content,
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename={request.filename}.csv"},
            )
        elif request.format == "json":
            content = export_service.export_json(request.data, request.filename)
            return Response(
                content=content,
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename={request.filename}.json"},
            )
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {request.format}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
