"""Shared dependencies for the FastAPI application"""

from typing import Annotated

from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.utilities import get_elapsed_time
from app.database import get_session
from app.repositories.booking import BookingRepository
from app.repositories.room import RoomsRepository
from app.repositories.user import UsersRepository
from app.services.booking import BookingService
from app.services.room import RoomsService
from app.services.user import UsersService

ExecTimeLoggerDep = Depends(get_elapsed_time, scope="request")


DBSessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_users_repository(session: DBSessionDep) -> UsersRepository:
    return UsersRepository(session)


def get_rooms_repository(session: DBSessionDep) -> RoomsRepository:
    return RoomsRepository(session)


def get_booking_repository(session: DBSessionDep) -> BookingRepository:
    return BookingRepository(session)


UsersRepositoryDep = Annotated[UsersRepository, Depends(get_users_repository)]
RoomsRepositoryDep = Annotated[RoomsRepository, Depends(get_rooms_repository)]
BookingRepositoryDep = Annotated[BookingRepository, Depends(get_booking_repository)]


def get_users_service(
    user_repository: UsersRepositoryDep,
    booking_repository: BookingRepositoryDep,
) -> UsersService:
    return UsersService(user_repository, booking_repository)


def get_rooms_service(
    room_repository: RoomsRepositoryDep,
    booking_repository: BookingRepositoryDep,
) -> RoomsService:
    return RoomsService(room_repository, booking_repository)


def get_booking_service(
    booking_repository: BookingRepositoryDep,
    users_repository: UsersRepositoryDep,
    room_repository: RoomsRepositoryDep,
) -> BookingService:
    return BookingService(booking_repository, users_repository, room_repository)


UsersServiceDep = Annotated[UsersService, Depends(get_users_service)]
RoomsServiceDep = Annotated[RoomsService, Depends(get_rooms_service)]
BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
