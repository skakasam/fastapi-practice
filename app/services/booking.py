"""Booking domain service."""

from app.database import write_transaction
from app.exceptions import NotFoundError
from app.models.booking import Booking
from app.repositories.booking import BookingRepository
from app.repositories.room import RoomsRepository
from app.repositories.user import UsersRepository
from app.schemas.booking import (
    BookingCreate,
    BookingQuery,
    BookingRead,
    BookingUpdate,
    validate_booking_date_range,
)
from app.schemas.common import BookingInfo


class BookingService:
    def __init__(
        self,
        booking_repository: BookingRepository,
        user_repository: UsersRepository,
        room_repository: RoomsRepository,
    ):
        self.booking_repository = booking_repository
        self.user_repository = user_repository
        self.room_repository = room_repository

    async def _ensure_room_exists(self, room_id: int) -> None:
        if await self.room_repository.get_room(room_id) is None:
            raise NotFoundError(
                resource="Room",
                resource_id=room_id,
                message=f"Room with id {room_id} not found",
            )

    async def _ensure_user_exists(self, user_id: int) -> None:
        if await self.user_repository.get_user(user_id) is None:
            raise NotFoundError(
                resource="User",
                resource_id=user_id,
                message=f"User with id {user_id} not found",
            )

    async def _find_booking(self, id: int) -> Booking:
        booking = await self.booking_repository.get_booking(id)
        if not booking:
            raise NotFoundError(
                resource="Booking",
                resource_id=id,
                message=f"Booking with id {id} not found",
            )
        return booking

    def _convert_booking(self, booking: Booking) -> BookingRead:
        return BookingRead.model_validate(booking, from_attributes=True)

    def _convert_booking_info(self, booking: Booking) -> BookingInfo:
        return BookingInfo.model_validate(booking, from_attributes=True)

    async def create_booking(self, booking_input: BookingCreate) -> BookingRead:
        async with write_transaction(self.booking_repository.session):
            await self._ensure_room_exists(booking_input.room_id)
            await self._ensure_user_exists(booking_input.user_id)
            new_booking = Booking.model_validate(booking_input)
            created_booking = await self.booking_repository.create_or_update_booking(new_booking)
            result = self._convert_booking(created_booking)
        return result

    async def list_bookings(self, query: BookingQuery) -> list[BookingRead]:
        bookings = await self.booking_repository.list_bookings(query)
        return [self._convert_booking(booking) for booking in bookings]

    async def get_booking(self, id: int) -> BookingRead:
        booking = await self._find_booking(id)
        return self._convert_booking(booking)

    async def get_booking_info(self, id: int) -> BookingInfo:
        booking = await self.booking_repository.get_booking_info(id)
        if not booking:
            raise NotFoundError(
                resource="Booking",
                resource_id=id,
                message=f"Booking with id {id} not found",
            )
        return self._convert_booking_info(booking)

    async def update_booking(self, id: int, booking_input: BookingUpdate) -> BookingRead:
        async with write_transaction(self.booking_repository.session):
            if booking_input.room_id is not None:
                await self._ensure_room_exists(booking_input.room_id)
            if booking_input.user_id is not None:
                await self._ensure_user_exists(booking_input.user_id)
            booking = await self._find_booking(id)
            validate_booking_date_range(
                booking_input.checkin_dttm
                if booking_input.checkin_dttm is not None
                else booking.checkin_dttm,
                booking_input.checkout_dttm
                if booking_input.checkout_dttm is not None
                else booking.checkout_dttm,
            )
            updated_booking = booking.sqlmodel_update(booking_input.model_dump(exclude_unset=True))
            saved_booking = await self.booking_repository.create_or_update_booking(updated_booking)
            result = self._convert_booking(saved_booking)
        return result

    async def delete_booking(self, id: int) -> None:
        async with write_transaction(self.booking_repository.session):
            booking = await self._find_booking(id)
            await self.booking_repository.delete_booking(booking)
