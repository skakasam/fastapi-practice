"""Room domain service."""

from app.database import write_transaction
from app.exceptions import BadRequestError, NotFoundError
from app.models.room import Room
from app.repositories.room import RoomsRepository
from app.schemas.booking import BookingRead
from app.schemas.room import RoomCreate, RoomQuery, RoomRead, RoomUpdate


class RoomsService:
    def __init__(self, repository: RoomsRepository):
        self.repository = repository

    async def _find_room(self, id: int) -> Room:
        room = await self.repository.get_room(id)
        if room is None:
            raise NotFoundError(
                resource="Room",
                resource_id=id,
                message=f"Room with id {id} not found",
            )
        return room

    async def _find_room_with_bookings(self, id: int) -> Room:
        room = await self.repository.get_room_bookings(id)
        if room is None:
            raise NotFoundError(
                resource="Room",
                resource_id=id,
                message=f"Room with id {id} not found",
            )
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

    async def list_room_bookings(self, room_id: int) -> list[BookingRead]:
        room = await self._find_room_with_bookings(room_id)
        bookings = room.bookings
        return [BookingRead.model_validate(booking, from_attributes=True) for booking in bookings]

    async def update_room(self, id: int, room_input: RoomUpdate) -> RoomRead:
        async with write_transaction(self.repository.session):
            room = await self._find_room(id)
            updated_room = room.sqlmodel_update(room_input.model_dump(exclude_unset=True))
            saved_room = await self.repository.create_or_update_room(updated_room)
            result = self._convert_room(saved_room)
        return result

    async def delete_room(self, id: int) -> None:
        async with write_transaction(self.repository.session):
            room = await self._find_room_with_bookings(id)
            bookings = room.bookings
            if await self.repository.has_bookings(id):
                raise BadRequestError(
                    message=f"Cannot delete room with id {id} because it has associated bookings",
                    details={
                        "room_id": id,
                        "bookings": [booking.model_dump() for booking in bookings],
                    },
                )
            await self.repository.delete_room(room)
