"""Rooms DB repository"""

import sqlite3

from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import RoomNameConflictError
from app.models.rooms_model import Room
from app.schemas.rooms_schema import RoomQuery


class RoomsRepo:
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

        # Execute the query with ordering, limit, and offset for pagination
        rooms = await self.session.exec(
            statement.order_by(col(Room.id))
            .limit(params.limit)
            .offset((params.page - 1) * params.limit)
        )

        return list(rooms.all())

    async def get_room(self, room_id: int) -> Room | None:
        result = await self.session.exec(select(Room).where(Room.id == room_id))
        return result.first()

    async def create_or_update_room(self, room: Room) -> Room:
        self.session.add(room)

        try:
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            if (
                isinstance(exc.orig, sqlite3.IntegrityError)
                and exc.orig.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
                and str(exc.orig) == "UNIQUE constraint failed: rooms.name"
            ):
                raise RoomNameConflictError(
                    "A room with this name already exists"
                ) from exc
            raise

        await self.session.refresh(room)
        return room

    async def delete_room(self, room: Room) -> None:
        await self.session.delete(room)
        await self.session.commit()
