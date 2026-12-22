"""Rooms domain service"""

from app.exceptions import RoomNotFoundError
from app.models.rooms_model import Room
from app.repos.rooms_repo import RoomsRepo
from app.schemas.rooms_schema import RoomCreate, RoomQuery, RoomRead, RoomUpdate


class RoomsService:
    def __init__(self, repo: RoomsRepo):
        self.repo = repo

    def _find_room(self, id: int) -> Room:
        room = self.repo.get_room(id)
        if room is None:
            raise RoomNotFoundError(f"Room with id {id} not found")
        return room

    def _convert_room(self, room: Room) -> RoomRead:
        return RoomRead.model_validate(room, from_attributes=True)

    def create_room(self, room_input: RoomCreate) -> RoomRead:
        new_room = Room.model_validate(room_input)
        return self._convert_room(self.repo.create_or_update_room(new_room))

    def list_rooms(self, params: RoomQuery) -> list[RoomRead]:
        return [self._convert_room(room) for room in self.repo.list_rooms(params)]

    def get_room(self, room_id: int) -> RoomRead:
        room = self._find_room(room_id)
        return self._convert_room(room)

    def update_room(self, id: int, room_input: RoomUpdate) -> RoomRead:
        room = self._find_room(id)
        updated_room = room.sqlmodel_update(room_input.model_dump(exclude_unset=True))
        return self._convert_room(self.repo.create_or_update_room(updated_room))

    def delete_room(self, id: int) -> None:
        room = self._find_room(id)
        self.repo.delete_room(room)
