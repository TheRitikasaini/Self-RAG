from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routes import router
from app.core.exceptions import global_exception_handler
from app.core.middleware import log_requests
from app.core.settings import get_settings
from app.models.base import ApiResponse, ErrorDetail

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Backend API for the Self-RAG system",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Request-ID"],
)
app.middleware("http")(log_requests)
app.add_exception_handler(Exception, global_exception_handler)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=ApiResponse(
            success=False,
            message="Request validation failed.",
            errors=[ErrorDetail(code="VALIDATION_ERROR", detail="Please check the request fields.")],
        ).model_dump(),
    )

app.include_router(router, prefix=settings.api_prefix)
