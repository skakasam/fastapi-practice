"""Room database repository."""

import sqlite3

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import col, exists, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import ConflictError
from app.models.booking import Booking
from app.models.room import Room
from app.schemas.room import RoomQuery


class RoomsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_rooms(self, params: RoomQuery) -> list[Room]:
        statement = select(Room)

        # Apply filters based on query parameters
        if params.min_price is not None:
            statement = statement.where(Room.price_per_night >= params.min_price)
        if params.max_price is not None:
            statement = statement.where(Room.price_per_night <= params.max_price)
        if params.search:
            statement = statement.where(col(Room.name).ilike(f"%{params.search}%"))
        if params.room_type:
            statement = statement.where(Room.room_type == params.room_type)
        if params.has_bookings is not None:
            statement = statement.where(
                exists().where(col(Booking.room_id) == Room.id)
                if params.has_bookings
                else ~exists().where(col(Booking.room_id) == Room.id)
            )

        # Execute the query with ordering, limit, and offset for pagination
        rooms = await self.session.exec(
            statement.order_by(col(Room.id))
            .limit(params.limit)
            .offset((params.page - 1) * params.limit)
        )

        return list(rooms.all())

    async def get_room(self, room_id: int) -> Room | None:
        statement = select(Room).where(Room.id == room_id)
        result = await self.session.exec(statement)
        return result.first()

    async def get_room_bookings(self, room_id: int) -> Room | None:
        statement = (
            select(Room)
            .where(Room.id == room_id)
            # Load bookings relationship eagerly to avoid lazy loading
            .options(selectinload(Room.bookings))  # type: ignore
        )
        result = await self.session.exec(statement)
        return result.first()

    async def get_room_stats(self, room_id: int) -> tuple[Room, int, int] | None:
        statement = (
            select(
                Room,
                func.count(col(Booking.id)).label("total_bookings"),
                func.count(col(Booking.user_id).distinct()).label("total_guests"),
            )
            .outerjoin(Booking, col(Booking.room_id) == Room.id)
            .where(Room.id == room_id)
            .group_by(col(Room.id))
        )
        result = await self.session.exec(statement)
        return result.first()

    async def has_bookings(self, room_id: int) -> bool:
        statement = select(Booking.id).where(Booking.room_id == room_id).limit(1)
        result = await self.session.exec(statement)
        return result.first() is not None

    async def create_or_update_room(self, room: Room) -> Room:
        self.session.add(room)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            if (
                isinstance(exc.orig, sqlite3.IntegrityError)
                and exc.orig.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
                and str(exc.orig) == "UNIQUE constraint failed: rooms.name"
            ):
                raise ConflictError(
                    resource="Room",
                    resource_id=room.name,
                    message=f"A room with name {room.name} already exists",
                ) from exc
            raise
        await self.session.refresh(room)
        return room

    async def delete_room(self, room: Room) -> None:
        await self.session.delete(room)
        await self.session.flush()
