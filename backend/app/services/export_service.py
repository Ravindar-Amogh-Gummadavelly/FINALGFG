"""Export service — CSV and JSON generation."""
import csv
import io
import json
import logging

logger = logging.getLogger(__name__)


def export_csv(data: list[dict], filename: str = "export") -> bytes:
    """Export data as CSV bytes."""
    if not data:
        return b""

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue().encode("utf-8")


def export_json(data: list[dict], filename: str = "export") -> bytes:
    """Export data as JSON bytes."""
    return json.dumps(data, indent=2, default=str).encode("utf-8")
