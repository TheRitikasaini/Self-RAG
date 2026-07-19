from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.logger import logger
from app.models.base import (
    ApiResponse,
    ErrorDetail,
)

class RagServiceError(Exception):
    """Raised when the RAG workflow cannot complete a request safely."""


class DocumentIngestionError(Exception):
    """Raised when a submitted web document cannot be ingested."""


async def global_exception_handler(
    request: Request,
    exc: Exception,
):

    logger.exception("Unhandled request error: %s", exc)

    return JSONResponse(
        status_code=500,
        content=ApiResponse(
            success=False,
            message="Internal server error.",
            errors=[
                ErrorDetail(code="INTERNAL_SERVER_ERROR", detail="An unexpected error occurred."),
            ],
        ).model_dump(),
    )
