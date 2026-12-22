"""Entry point for the FastAPI application"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

# from app.database import init_db
from app.core.logging import configure_logging
from app.dependencies import ExecTimeLoggerDep
from app.routers.general_api import router as general_router
from app.routers.preferences_api import router as preferences_router
from app.routers.rooms_api import router as rooms_router

openapi_tags = [
    {"name": "General", "description": "Endpoints for **_app_** information"},
    {"name": "Rooms", "description": "Endpoints for **_room_** management"},
    {"name": "Preferences", "description": "Endpoints for **_cookie_** management"},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup tasks before the FastAPI app starts
    # await init_db()
    configure_logging()

    # Yield control to the FastAPI app
    yield

    # Cleanup tasks after the FastAPI app stops


app = FastAPI(
    title="Rent-A-Room",
    description="A practice Rent-A-Room application using FastAPI",
    version="0.1.0",
    contact={"name": "App Support", "email": "support@example.com"},
    lifespan=lifespan,
    dependencies=[ExecTimeLoggerDep],
    openapi_tags=openapi_tags,
)
app.include_router(general_router, prefix="", tags=["General"])
app.include_router(rooms_router, prefix="/rooms", tags=["Rooms"])
app.include_router(preferences_router, prefix="/preferences", tags=["Preferences"])


def main() -> None:
    print("Rent-A-Room Application")
