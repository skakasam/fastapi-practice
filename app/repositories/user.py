"""User database repository."""

import sqlite3

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import col, exists, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import ConflictError
from app.models.booking import Booking
from app.models.room import Room
from app.models.user import User
from app.schemas.user import UserQuery


class UsersRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_users(self, params: UserQuery) -> list[User]:
        statement = select(User)

        # Apply filters based on query parameters
        if params.search:
            statement = statement.where(col(User.name).ilike(f"%{params.search}%"))
        if params.email:
            statement = statement.where(col(User.email).ilike(f"%{params.email}%"))
        if params.phone:
            statement = statement.where(User.phone == params.phone)
        if params.has_bookings is not None:
            statement = statement.where(
                exists().where(col(Booking.user_id) == User.id)
                if params.has_bookings
                else ~exists().where(col(Booking.user_id) == User.id)
            )

        # Execute the query with ordering, limit, and offset for pagination
        users = await self.session.exec(
            statement.order_by(col(User.id))
            .limit(params.limit)
            .offset((params.page - 1) * params.limit)
        )

        return list(users.all())

    async def get_user(self, user_id: int) -> User | None:
        statement = select(User).where(User.id == user_id)
        result = await self.session.exec(statement)
        return result.first()

    async def get_user_bookings(self, user_id: int) -> User | None:
        statement = (
            select(User)
            .where(User.id == user_id)
            # Load bookings relationship eagerly to avoid lazy loading
            .options(selectinload(User.bookings))  # type: ignore
        )
        result = await self.session.exec(statement)
        user = result.first()
        return user

    async def get_user_stays(self, user_id: int) -> list[Room]:
        statement = (
            select(Room)
            .join(Booking, col(Booking.room_id) == Room.id)
            .where(Booking.user_id == user_id)
            .distinct()
        )
        rooms = await self.session.exec(statement)
        return list(rooms.all())

    async def has_bookings(self, user_id: int) -> bool:
        statement = select(Booking.id).where(Booking.user_id == user_id).limit(1)
        result = await self.session.exec(statement)
        return result.first() is not None

    async def create_or_update_user(self, user: User) -> User:
        self.session.add(user)
        try:
            await self.session.flush()
        except IntegrityError as exc:
            if (
                isinstance(exc.orig, sqlite3.IntegrityError)
                and exc.orig.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
                and str(exc.orig) == "UNIQUE constraint failed: users.email"
            ):
                raise ConflictError(
                    resource="User",
                    resource_id=user.email,
                    message=f"A user with email {user.email} already exists",
                ) from exc
            raise
        await self.session.refresh(user)
        return user

    async def delete_user(self, user: User) -> None:
        await self.session.delete(user)
        await self.session.flush()
