"""Rooms DB repository"""

import sqlite3

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, select

from app.exceptions import RoomNameConflictError
from app.models.rooms_model import Room
from app.schemas.rooms_schema import RoomQuery


class RoomsRepo:
    def __init__(self, session: Session):
        self.session = session

    def list_rooms(self, params: RoomQuery) -> list[Room]:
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
        rooms = self.session.exec(
            statement.order_by(col(Room.id))
            .limit(params.limit)
            .offset((params.page - 1) * params.limit)
        ).all()

        return list(rooms)

    def get_room(self, room_id: int) -> Room | None:
        return self.session.exec(select(Room).where(Room.id == room_id)).first()

    def create_or_update_room(self, room: Room) -> Room:
        self.session.add(room)
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            if (
                isinstance(exc.orig, sqlite3.IntegrityError)
                and exc.orig.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
                and str(exc.orig) == "UNIQUE constraint failed: rooms.name"
            ):
                raise RoomNameConflictError(
                    "A room with this name already exists"
                ) from exc
            raise
        self.session.refresh(room)
        return room

    def delete_room(self, room: Room) -> None:
        self.session.delete(room)
        self.session.commit()
