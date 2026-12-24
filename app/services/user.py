"""User domain service."""

from app.database import write_transaction
from app.exceptions import UserHasBookingsError, UserNotFoundError
from app.models.user import User
from app.repositories.user import UsersRepository
from app.schemas.user import UserCreate, UserQuery, UserRead, UserUpdate


class UsersService:
    def __init__(self, repository: UsersRepository):
        self.repository = repository

    async def _find_user(self, id: int) -> User:
        user = await self.repository.get_user(id)
        if user is None:
            raise UserNotFoundError(f"User with id {id} not found")
        return user

    def _convert_user(self, user: User) -> UserRead:
        return UserRead.model_validate(user, from_attributes=True)

    async def create_user(self, user_input: UserCreate) -> UserRead:
        async with write_transaction(self.repository.session):
            new_user = User.model_validate(user_input)
            created_user = await self.repository.create_or_update_user(new_user)
            result = self._convert_user(created_user)
        return result

    async def list_users(self, params: UserQuery) -> list[UserRead]:
        users = await self.repository.list_users(params)
        return [self._convert_user(user) for user in users]

    async def get_user(self, user_id: int) -> UserRead:
        user = await self._find_user(user_id)
        return self._convert_user(user)

    async def update_user(self, id: int, user_input: UserUpdate) -> UserRead:
        async with write_transaction(self.repository.session):
            user = await self._find_user(id)
            updated_user = user.sqlmodel_update(user_input.model_dump(exclude_unset=True))
            saved_user = await self.repository.create_or_update_user(updated_user)
            result = self._convert_user(saved_user)
        return result

    async def delete_user(self, id: int) -> None:
        async with write_transaction(self.repository.session):
            user = await self._find_user(id)
            if await self.repository.has_bookings(id):
                raise UserHasBookingsError("Cannot delete a user with bookings")
            await self.repository.delete_user(user)
