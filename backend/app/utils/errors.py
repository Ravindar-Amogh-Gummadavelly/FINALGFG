"""Structured error handling for InsightFlow AI."""


class InsightFlowError(Exception):
    """Base exception for all InsightFlow errors."""

    def __init__(self, message: str, code: str = "INTERNAL_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(InsightFlowError):
    """Raised when input validation fails."""

    def __init__(self, message: str):
        super().__init__(message, code="VALIDATION_ERROR", status_code=400)


class DatasetNotFoundError(InsightFlowError):
    """Raised when a requested dataset does not exist."""

    def __init__(self, dataset_id: str = ""):
        msg = f"Dataset '{dataset_id}' not found" if dataset_id else "No dataset found"
        super().__init__(msg, code="DATASET_NOT_FOUND", status_code=404)


class SQLGenerationError(InsightFlowError):
    """Raised when SQL generation fails or produces invalid output."""

    def __init__(self, message: str = "Failed to generate SQL from query"):
        super().__init__(message, code="SQL_GENERATION_ERROR", status_code=422)


class LLMQuotaError(InsightFlowError):
    """Raised when the LLM API quota is exhausted."""

    def __init__(self):
        super().__init__(
            "AI Rate Limit Reached. Please wait a moment and try again.",
            code="LLM_QUOTA_ERROR",
            status_code=429,
        )


class LLMTimeoutError(InsightFlowError):
    """Raised when the LLM API times out."""

    def __init__(self):
        super().__init__(
            "The AI model took too long to respond. Please try again.",
            code="LLM_TIMEOUT_ERROR",
            status_code=504,
        )


class FileIngestionError(InsightFlowError):
    """Raised when CSV file ingestion fails."""

    def __init__(self, message: str = "CSV ingestion failed"):
        super().__init__(message, code="INGESTION_ERROR", status_code=400)


def error_to_response(error: InsightFlowError) -> dict:
    """Convert an InsightFlowError to a JSON-serializable response dict."""
    return {
        "status": "error",
        "code": error.code,
        "message": error.message,
    }
