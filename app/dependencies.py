"""Shared dependencies for the FastAPI application"""

from typing import Annotated

from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.utilities import get_elapsed_time
from app.database import get_session
from app.repositories.booking import BookingRepository
from app.repositories.room import RoomsRepository
from app.services.booking import BookingService
from app.services.room import RoomsService

ExecTimeLoggerDep = Depends(get_elapsed_time, scope="request")


DBSessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_rooms_repository(session: DBSessionDep) -> RoomsRepository:
    return RoomsRepository(session)


def get_booking_repository(session: DBSessionDep) -> BookingRepository:
    return BookingRepository(session)


RoomsRepositoryDep = Annotated[RoomsRepository, Depends(get_rooms_repository)]
BookingRepositoryDep = Annotated[BookingRepository, Depends(get_booking_repository)]


def get_rooms_service(repository: RoomsRepositoryDep) -> RoomsService:
    return RoomsService(repository)


def get_booking_service(
    repository: BookingRepositoryDep, rooms: RoomsRepositoryDep
) -> BookingService:
    return BookingService(repository, rooms)


RoomsServiceDep = Annotated[RoomsService, Depends(get_rooms_service)]
BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
