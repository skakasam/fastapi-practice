"""Booking domain service."""

from app.database import write_transaction
from app.exceptions import BookingNotFoundError, RoomNotFoundError
from app.models.booking import Booking
from app.repositories.booking import BookingRepository
from app.repositories.room import RoomsRepository
from app.schemas.booking import (
    BookingCreate,
    BookingQuery,
    BookingRead,
    BookingUpdate,
    validate_booking_date_range,
)


class BookingService:
    def __init__(self, repository: BookingRepository, rooms: RoomsRepository):
        self.repository = repository
        self.rooms = rooms

    async def _ensure_room_exists(self, room_id: int) -> None:
        if await self.rooms.get_room(room_id) is None:
            raise RoomNotFoundError(f"Room with id {room_id} not found")

    async def _find_booking(self, id: int) -> Booking:
        booking = await self.repository.get_booking(id)
        if not booking:
            raise BookingNotFoundError(f"Booking with ID {id} not found")
        return booking

    def _convert_booking(self, booking: Booking) -> BookingRead:
        return BookingRead.model_validate(booking, from_attributes=True)

    async def create_booking(self, booking_input: BookingCreate) -> BookingRead:
        async with write_transaction(self.repository.session):
            await self._ensure_room_exists(booking_input.room_id)
            new_booking = Booking.model_validate(booking_input)
            created_booking = await self.repository.create_or_update_booking(new_booking)
            result = self._convert_booking(created_booking)
        return result

    async def list_bookings(self, query: BookingQuery) -> list[BookingRead]:
        bookings = await self.repository.list_bookings(query)
        return [self._convert_booking(booking) for booking in bookings]

    async def get_booking(self, id: int) -> BookingRead:
        booking = await self._find_booking(id)
        return self._convert_booking(booking)

    async def update_booking(
        self, id: int, booking_input: BookingUpdate
    ) -> BookingRead:
        async with write_transaction(self.repository.session):
            if booking_input.room_id is not None:
                await self._ensure_room_exists(booking_input.room_id)
            booking = await self._find_booking(id)
            validate_booking_date_range(
                booking_input.checkin_dttm
                if booking_input.checkin_dttm is not None
                else booking.checkin_dttm,
                booking_input.checkout_dttm
                if booking_input.checkout_dttm is not None
                else booking.checkout_dttm,
            )
            updated_booking = booking.sqlmodel_update(
                booking_input.model_dump(exclude_unset=True)
            )
            saved_booking = await self.repository.create_or_update_booking(updated_booking)
            result = self._convert_booking(saved_booking)
        return result

    async def delete_booking(self, id: int) -> None:
        async with write_transaction(self.repository.session):
            booking = await self._find_booking(id)
            await self.repository.delete_booking(booking)
