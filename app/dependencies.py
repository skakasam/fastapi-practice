"""Shared dependencies for the FastAPI application"""

from typing import Annotated

from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.utilities import get_elapsed_time
from app.database import get_session
from app.repos.rooms_repo import RoomsRepo
from app.services.rooms_service import RoomsService

DBSessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_rooms_repo(session: DBSessionDep) -> RoomsRepo:
    return RoomsRepo(session)


RoomsRepoDep = Annotated[RoomsRepo, Depends(get_rooms_repo)]


def get_rooms_service(repo: RoomsRepoDep) -> RoomsService:
    return RoomsService(repo)


RoomsServiceDep = Annotated[RoomsService, Depends(get_rooms_service)]


ExecTimeLoggerDep = Depends(get_elapsed_time, scope="request")
