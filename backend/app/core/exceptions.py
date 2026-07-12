from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.logger import logger
from app.models.base import (
    ApiResponse,
    ErrorDetail,
)

async def global_exception_handler(
    request: Request,
    exc: Exception,
):

    logger.exception(exc)

    return JSONResponse(
        status_code=500,
        content=ApiResponse(
            success=False,
            message="Internal server error.",
            errors=[
                ErrorDetail(
                    code="INTERNAL_SERVER_ERROR",
                    detail=str(exc),
                )
            ],
        ).model_dump(),
    )