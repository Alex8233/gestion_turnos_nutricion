from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.services.exceptions import (
    BusinessError,
    NotFoundError,
    ConflictError,
    ValidationError,
    AuthenticationError,
    PermissionDeniedError
)


def register_error_handlers(app: FastAPI) -> None:

    @app.exception_handler(BusinessError)
    async def business_error_handler(
        request: Request,
        exc: BusinessError
    ) -> JSONResponse:

        headers = None

        if isinstance(exc, NotFoundError):
            status_code = 404

        elif isinstance(exc, ConflictError):
            status_code = 409

        elif isinstance(exc, ValidationError):
            status_code = 422

        elif isinstance(exc, AuthenticationError):
            status_code = 401
            headers = {"WWW-Authenticate": "Bearer"}

        elif isinstance(exc, PermissionDeniedError):
            status_code = 403

        else:
            status_code = 400

        return JSONResponse(
            status_code=status_code,
            content={"detail": str(exc)},
            headers=headers
        )