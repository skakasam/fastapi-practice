"""Entry point for the FastAPI application"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import configure_logging
from app.database import init_db  # , seed_db
from app.dependencies import ExecTimeLoggerDep
from app.exceptions import (
    AppException,
    create_app_error_response,
    create_std_error_response,
)
from app.routers.bookings import router as bookings_router
from app.routers.general import router as general_router
from app.routers.preferences import router as preferences_router
from app.routers.rooms import router as rooms_router
from app.routers.users import router as users_router
from app.settings import get_settings

openapi_tags = [
    {"name": "General", "description": "Endpoints for **_app_** information"},
    {"name": "Users", "description": "Endpoints for **_user_** management"},
    {"name": "Rooms", "description": "Endpoints for **_room_** management"},
    {"name": "Bookings", "description": "Endpoints for **_booking_** management"},
    {"name": "Preferences", "description": "Endpoints for **_cookie_** management"},
]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    # Startup tasks before the FastAPI app starts
    await init_db()
    # await seed_db()
    configure_logging(get_settings().config.log_level)

    # Yield control to the FastAPI app
    yield

    # Cleanup tasks after the FastAPI app stops


app = FastAPI(
    title=get_settings().config.app_title,
    description="A practice Rent-A-Room application using FastAPI",
    version="0.1.0",
    contact={"name": "App Support", "email": "support@example.com"},
    lifespan=lifespan,
    dependencies=[ExecTimeLoggerDep],
    openapi_tags=openapi_tags,
)


@app.exception_handler(AppException)
async def handle_app_exception(request: Request, exc: AppException) -> JSONResponse:
    """Handle all application-specific exceptions"""
    return JSONResponse(status_code=exc.status_code, content=create_app_error_response(exc))


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle all fastapi-specific request validation errors"""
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


@app.exception_handler(StarletteHTTPException)
async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Handle all starlette-specific HTTP exceptions"""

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


@app.exception_handler(Exception)
async def handle_generic_exception(request: Request, exc: Exception) -> JSONResponse:
    """Handle all other unhandled exceptions"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=create_std_error_response(
            error_code="INTERNAL_SERVER_ERROR",
            message="An unexpected error occurred. Please try again later.",
            details={"exception": str(exc)},
        ),
    )


app.include_router(general_router, prefix="", tags=["General"])
app.include_router(users_router, prefix="/users", tags=["Users"])
app.include_router(rooms_router, prefix="/rooms", tags=["Rooms"])
app.include_router(bookings_router, prefix="/bookings", tags=["Bookings"])
app.include_router(preferences_router, prefix="/preferences", tags=["Preferences"])
