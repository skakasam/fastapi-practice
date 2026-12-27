"""Entry point for the FastAPI application"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import configure_logging
from app.database import init_db  # , seed_db
from app.dependencies import ExecTimeLoggerDep
from app.exceptions import (
    AppException,
    app_exception_handler,
    generic_exception_handler,
    http_exception_handler,
    validation_error_handler,
)
from app.routers.bookings import router as bookings_router
from app.routers.general import router as general_router
from app.routers.preferences import router as preferences_router
from app.routers.rooms import router as rooms_router
from app.routers.users import router as users_router
from app.settings import get_settings

settings = get_settings()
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
    configure_logging(settings.config.log_level)

    # Yield control to the FastAPI app
    yield

    # Cleanup tasks after the FastAPI app stops


app = FastAPI(
    title=settings.config.app_title,
    description="A practice Rent-A-Room application using FastAPI",
    version="0.1.0",
    contact={"name": "App Support", "email": "support@example.com"},
    lifespan=lifespan,
    dependencies=[ExecTimeLoggerDep],
    openapi_tags=openapi_tags,
)

app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

app.include_router(general_router, prefix="", tags=["General"])
app.include_router(users_router, prefix="/users", tags=["Users"])
app.include_router(rooms_router, prefix="/rooms", tags=["Rooms"])
app.include_router(bookings_router, prefix="/bookings", tags=["Bookings"])
app.include_router(preferences_router, prefix="/preferences", tags=["Preferences"])
