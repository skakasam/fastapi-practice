"""Rooms domain service"""

from app.exceptions import RoomNotFoundError
from app.models.rooms_model import Room
from app.repos.rooms_repo import RoomsRepo
from app.schemas.rooms_schema import RoomCreate, RoomQuery, RoomRead, RoomUpdate


class RoomsService:
    def __init__(self, repo: RoomsRepo):
        self.repo = repo

    async def _find_room(self, id: int) -> Room:
        room = await self.repo.get_room(id)
        if room is None:
            raise RoomNotFoundError(f"Room with id {id} not found")
        return room

    def _convert_room(self, room: Room) -> RoomRead:
        return RoomRead.model_validate(room, from_attributes=True)

    async def create_room(self, room_input: RoomCreate) -> RoomRead:
        new_room = Room.model_validate(room_input)
        created_room = await self.repo.create_or_update_room(new_room)
        return self._convert_room(created_room)

    async def list_rooms(self, params: RoomQuery) -> list[RoomRead]:
        rooms = await self.repo.list_rooms(params)
        return [self._convert_room(room) for room in rooms]

    async def get_room(self, room_id: int) -> RoomRead:
        room = await self._find_room(room_id)
        return self._convert_room(room)

    async def update_room(self, id: int, room_input: RoomUpdate) -> RoomRead:
        room = await self._find_room(id)
        updated_room = room.sqlmodel_update(room_input.model_dump(exclude_unset=True))
        return self._convert_room(await self.repo.create_or_update_room(updated_room))

    async def delete_room(self, id: int) -> None:
        room = await self._find_room(id)
        await self.repo.delete_room(room)
