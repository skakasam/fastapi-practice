"""Room domain service."""

from app.database import write_transaction
from app.exceptions import RoomHasBookingsError, RoomNotFoundError
from app.models.room import Room
from app.repositories.room import RoomsRepository
from app.schemas.room import RoomCreate, RoomQuery, RoomRead, RoomUpdate


class RoomsService:
    def __init__(self, repository: RoomsRepository):
        self.repository = repository

    async def _find_room(self, id: int) -> Room:
        room = await self.repository.get_room(id)
        if room is None:
            raise RoomNotFoundError(f"Room with id {id} not found")
        return room

    def _convert_room(self, room: Room) -> RoomRead:
        return RoomRead.model_validate(room, from_attributes=True)

    async def create_room(self, room_input: RoomCreate) -> RoomRead:
        async with write_transaction(self.repository.session):
            new_room = Room.model_validate(room_input)
            created_room = await self.repository.create_or_update_room(new_room)
            result = self._convert_room(created_room)
        return result

    async def list_rooms(self, params: RoomQuery) -> list[RoomRead]:
        rooms = await self.repository.list_rooms(params)
        return [self._convert_room(room) for room in rooms]

    async def get_room(self, room_id: int) -> RoomRead:
        room = await self._find_room(room_id)
        return self._convert_room(room)

    async def update_room(self, id: int, room_input: RoomUpdate) -> RoomRead:
        async with write_transaction(self.repository.session):
            room = await self._find_room(id)
            updated_room = room.sqlmodel_update(room_input.model_dump(exclude_unset=True))
            saved_room = await self.repository.create_or_update_room(updated_room)
            result = self._convert_room(saved_room)
        return result

    async def delete_room(self, id: int) -> None:
        async with write_transaction(self.repository.session):
            room = await self._find_room(id)
            if await self.repository.has_bookings(id):
                raise RoomHasBookingsError("Cannot delete a room with bookings")
            await self.repository.delete_room(room)
