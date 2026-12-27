"""Application exceptions."""

from typing import Any

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.utilities import curr_dttm_str


class AppException(Exception):
    """Base exception for all application errors"""

    def __init__(
        self,
        message: str,
        status_code: int,
        error_code: str = "INTERNAL_ERROR",
        details: dict[str, Any] | None = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class BadRequestError(AppException):
    """Base exception for all bad request errors"""

    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="BAD_REQUEST",
            details=details,
        )


class NotFoundError(AppException):
    """Base exception for all not found errors"""

    def __init__(
        self,
        resource: str,
        resource_id: Any,
        message: str | None = None,
    ):
        super().__init__(
            message or f"{resource} with ID {resource_id} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
            details={"resource": resource, "resource_id": resource_id},
        )


class ValidationError(AppException):
    """Base exception for all validation errors"""

    def __init__(
        self,
        field: str,
        message: str,
        value: Any | None = None,
    ):
        super().__init__(
            message or f"Invalid error for field '{field}': {message}",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            details={"field": field, "value": str(value) if value else None},
        )


class AuthenticationError(AppException):
    """Base exception for all authentication errors"""

    def __init__(
        self,
        message: str = "Authentication required",
    ):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_ERROR",
        )


class AuthorizationError(AppException):
    """Base exception for all authorization errors"""

    def __init__(
        self,
        action: str,
        resource: str,
        message: str | None = None,
    ):
        super().__init__(
            message=message or f"Not authorized to {action} {resource}",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTHORIZATION_ERROR",
            details={"action": action, "resource": resource},
        )


class ConflictError(AppException):
    """Base exception for all conflict errors"""

    def __init__(
        self,
        resource: str,
        resource_id: Any,
        message: str | None = None,
    ):
        super().__init__(
            message=message or f"{resource} with ID {resource_id} already exists",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CONFLICT_ERROR",
            details={"resource": resource, "resource_id": resource_id},
        )


class ExternalServiceError(AppException):
    """Base exception for all external service errors"""

    def __init__(
        self,
        service: str,
        message: str | None = None,
    ):
        super().__init__(
            message=message or f"External service '{service}' is unavailable",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="SERVICE_UNAVAILABLE",
            details={"service": service},
        )


def create_app_error_response(exc: AppException) -> dict[str, Any]:
    """Creates an application error response dictionary."""
    response: dict[str, Any] = {
        "error": {
            "code": exc.error_code,
            "message": exc.message,
        },
    }

    if exc.details:
        response["error"]["details"] = exc.details

    response["error"]["timestamp"] = curr_dttm_str()

    return response


def create_std_error_response(
    error_code: str, message: str, details: list[dict[str, Any]] | dict[str, Any] | None = None
) -> dict[str, Any]:
    """Creates a standardized error response dictionary."""
    response: dict[str, Any] = {
        "error": {
            "code": error_code,
            "message": message,
        },
    }

    if details:
        response["error"]["details"] = details

    response["error"]["timestamp"] = curr_dttm_str()

    return response


async def app_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all application-specific exceptions"""
    if not isinstance(exc, AppException):
        raise exc

    return JSONResponse(
        status_code=exc.status_code,
        content=create_app_error_response(exc),
    )


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all fastapi-specific request validation errors"""
    if not isinstance(exc, RequestValidationError):
        raise exc

    details = []
    for error in exc.errors():
        details.append(
            {
                "type": error["type"],
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=create_std_error_response(
            error_code="VALIDATION_ERROR",
            message="Request validation failed",
            details=details,
        ),
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all starlette-specific HTTP exceptions"""
    if not isinstance(exc, StarletteHTTPException):
        raise exc

    error_code_map = {
        status.HTTP_400_BAD_REQUEST: "BAD_REQUEST",
        status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
        status.HTTP_403_FORBIDDEN: "FORBIDDEN",
        status.HTTP_404_NOT_FOUND: "NOT_FOUND",
        status.HTTP_405_METHOD_NOT_ALLOWED: "METHOD_NOT_ALLOWED",
        status.HTTP_408_REQUEST_TIMEOUT: "REQUEST_TIMEOUT",
        status.HTTP_409_CONFLICT: "CONFLICT_ERROR",
        status.HTTP_429_TOO_MANY_REQUESTS: "TOO_MANY_REQUESTS",
        status.HTTP_500_INTERNAL_SERVER_ERROR: "INTERNAL_SERVER_ERROR",
        status.HTTP_502_BAD_GATEWAY: "BAD_GATEWAY",
        status.HTTP_503_SERVICE_UNAVAILABLE: "SERVICE_UNAVAILABLE",
        status.HTTP_504_GATEWAY_TIMEOUT: "GATEWAY_TIMEOUT",
    }

    return JSONResponse(
        status_code=exc.status_code,
        content=create_std_error_response(
            error_code=error_code_map.get(exc.status_code, "HTTP_ERROR"),
            message=str(exc.detail),
            details=None,
        ),
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all other unhandled exceptions"""

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=create_std_error_response(
            error_code="INTERNAL_SERVER_ERROR",
            message="An unexpected error occurred. Please try again later.",
            details={"exception": str(exc)},
        ),
    )
