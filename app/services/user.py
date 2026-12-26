"""User domain service."""

from app.database import write_transaction
from app.exceptions import BadRequestError, NotFoundError
from app.models.user import User
from app.repositories.booking import BookingRepository
from app.repositories.user import UsersRepository
from app.schemas.booking import BookingRead
from app.schemas.room import RoomRead
from app.schemas.user import UserCreate, UserQuery, UserRead, UserUpdate


class UsersService:
    def __init__(self, user_repository: UsersRepository, booking_repository: BookingRepository):
        self.user_repository = user_repository
        self.booking_repository = booking_repository

    async def _find_user(self, id: int) -> User:
        user = await self.user_repository.get_user(id)
        if user is None:
            raise NotFoundError(
                resource="User",
                resource_id=id,
                message=f"User with id {id} not found",
            )

        return user

    async def _find_user_with_bookings(self, id: int) -> User:
        user = await self.user_repository.get_user_bookings(id)
        if user is None:
            raise NotFoundError(
                resource="User",
                resource_id=id,
                message=f"User with id {id} not found",
            )

        return user

    def _convert_user(self, user: User) -> UserRead:
        return UserRead.model_validate(user, from_attributes=True)

    async def create_user(self, user_input: UserCreate) -> UserRead:
        async with write_transaction(self.user_repository.session):
            new_user = User.model_validate(user_input)
            created_user = await self.user_repository.create_or_update_user(new_user)
            result = self._convert_user(created_user)
        return result

    async def list_users(self, params: UserQuery) -> list[UserRead]:
        users = await self.user_repository.list_users(params)
        return [self._convert_user(user) for user in users]

    async def get_user(self, user_id: int) -> UserRead:
        user = await self._find_user(user_id)
        return self._convert_user(user)

    async def list_user_bookings(self, user_id: int) -> list[BookingRead]:
        user = await self._find_user_with_bookings(user_id)
        bookings = user.bookings
        return [BookingRead.model_validate(booking, from_attributes=True) for booking in bookings]

    async def list_user_stays(self, user_id: int) -> list[RoomRead]:
        await self._find_user_with_bookings(user_id)
        stays = await self.user_repository.get_user_stays(user_id)
        return [RoomRead.model_validate(room, from_attributes=True) for room in stays]

    async def update_user(self, id: int, user_input: UserUpdate) -> UserRead:
        async with write_transaction(self.user_repository.session):
            user = await self._find_user(id)
            updated_user = user.sqlmodel_update(user_input.model_dump(exclude_unset=True))
            saved_user = await self.user_repository.create_or_update_user(updated_user)
            result = self._convert_user(saved_user)
        return result

    async def delete_user(self, id: int) -> None:
        async with write_transaction(self.user_repository.session):
            user = await self._find_user_with_bookings(id)
            bookings = user.bookings
            if bookings:
                raise BadRequestError(
                    message=f"Cannot delete user with id {id} because they have associated bookings",
                    details={
                        "bookings": [booking.model_dump(mode="json") for booking in bookings],
                    },
                )
            await self.user_repository.delete_user(user)
