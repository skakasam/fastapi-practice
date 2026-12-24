"""Booking database repository."""

from datetime import datetime

from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import BookingConflictError
from app.models.booking import Booking
from app.schemas.booking import BookingQuery


class BookingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_bookings(self, query: BookingQuery) -> list[Booking]:
        statement = select(Booking)

        # Apply filters based on query parameters
        if query.room_id is not None:
            statement = statement.where(col(Booking.room_id) == query.room_id)
        if query.guest_name is not None:
            statement = statement.where(
                col(Booking.guest_name).ilike(f"%{query.guest_name}%")
            )
        if query.to_dttm is not None and query.from_dttm is not None:
            statement = statement.where(
                col(Booking.checkin_dttm) < query.to_dttm
            ).where(col(Booking.checkout_dttm) > query.from_dttm)

        # Execute the query with ordering, limit, and offset for pagination
        result = await self.session.exec(
            statement.order_by(col(Booking.id))
            .limit(query.limit)
            .offset((query.page - 1) * query.limit)
        )

        return list(result.all())

    async def get_booking(self, booking_id: int) -> Booking | None:
        statement = select(Booking).where(col(Booking.id) == booking_id)
        result = await self.session.exec(statement)
        return result.first()

    async def _find_overlapping_bookings(
        self, room_id: int, from_dttm: datetime, to_dttm: datetime
    ) -> list[Booking]:
        query = BookingQuery(room_id=room_id, from_dttm=from_dttm, to_dttm=to_dttm)
        return await self.list_bookings(query)

    async def _detect_booking_conflicts(
        self,
        room_id: int,
        from_dttm: datetime,
        to_dttm: datetime,
        exclude_booking_id: int | None = None,
    ) -> None:
        bookings = await self._find_overlapping_bookings(room_id, from_dttm, to_dttm)
        if exclude_booking_id is not None:
            bookings = [b for b in bookings if b.id != exclude_booking_id]
        if bookings:
            raise BookingConflictError(
                "Booking conflict detected for the given datetime range"
            )

    async def create_or_update_booking(self, booking: Booking) -> Booking:
        await self._detect_booking_conflicts(
            room_id=booking.room_id,
            from_dttm=booking.checkin_dttm,
            to_dttm=booking.checkout_dttm,
            exclude_booking_id=booking.id,
        )
        self.session.add(booking)
        await self.session.flush()
        await self.session.refresh(booking)
        return booking

    async def delete_booking(self, booking: Booking) -> None:
        await self.session.delete(booking)
        await self.session.flush()
