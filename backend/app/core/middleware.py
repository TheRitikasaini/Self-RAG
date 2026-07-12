import time
import uuid

from fastapi import Request

from app.core.logger import logger


async def log_requests(request: Request, call_next):

    request_id = str(uuid.uuid4())[:8]

    start = time.perf_counter()

    logger.info("[%s] %s %s",
                request_id,
                request.method,
                request.url.path)

    response = await call_next(request)

    duration = time.perf_counter() - start

    logger.info(
        "[%s] Completed in %.2fs",
        request_id,
        duration,
    )

    response.headers["X-Request-ID"] = request_id

    return response
