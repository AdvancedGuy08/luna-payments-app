from typing import TypedDict

from fastapi import FastAPI, Request, status
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse

import app.core.exceptions as app_exceptions


class ErrorResponse(TypedDict):
    error: bool
    code: str
    message: str


async def app_exception_handler(request: Request, exc: app_exceptions.AppException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    if isinstance(exc, app_exceptions.AuthenticationError):
        status_code = status.HTTP_401_UNAUTHORIZED
    elif isinstance(exc, app_exceptions.NotFoundError):
        status_code = status.HTTP_404_NOT_FOUND
    elif isinstance(exc, app_exceptions.PaymentIdempotencyError):
        status_code = status.HTTP_409_CONFLICT

    return JSONResponse(
        status_code=status_code,
        content=ErrorResponse(error=True, code=exc.error_code, message=exc.message),
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(error=True, code="HTTP_ERROR", message=exc.detail),
    )


def register_exceptions(app: FastAPI):
    app.add_exception_handler(app_exceptions.AppException, app_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
