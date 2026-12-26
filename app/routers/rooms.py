"""Rooms API router"""

from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.dependencies import RoomsServiceDep
from app.schemas.booking import BookingRead
from app.schemas.room import RoomCreate, RoomQuery, RoomRead, RoomStats, RoomUpdate

router = APIRouter()

RoomId = Annotated[int, Path(ge=1, description="The ID of the room")]


@router.get(
    path="",
    response_model=list[RoomRead],
    status_code=status.HTTP_200_OK,
    summary="Get all rooms matching the search criteria",
    response_description="Returns a list of all rooms filtered by the specified search criteria",
)
async def get_rooms(
    params: Annotated[RoomQuery, Query()], service: RoomsServiceDep
) -> list[RoomRead]:
    """Returns a list of all rooms"""

    rooms = await service.list_rooms(params)
    return rooms


@router.post(
    path="",
    response_model=RoomRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new room",
    response_description="Creates a new room and returns it",
    responses={
        status.HTTP_409_CONFLICT: {"description": "A room with this name already exists"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def create_room(room_input: RoomCreate, service: RoomsServiceDep) -> RoomRead:
    """Creates a new room"""
    created_room = await service.create_room(room_input)
    return created_room


@router.get(
    path="/{id}",
    response_model=RoomRead,
    status_code=status.HTTP_200_OK,
    summary="Get room by ID",
    response_description="Returns information about the specified room",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Room not found"}},
)
async def get_room(id: RoomId, service: RoomsServiceDep) -> RoomRead:
    """Returns information about the room"""
    room = await service.get_room(id)
    return room


@router.get(
    path="/{id}/bookings",
    response_model=list[BookingRead],
    status_code=status.HTTP_200_OK,
    summary="Get bookings for a room",
    response_description="Returns a list of all bookings for the specified room",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Room not found"}},
)
async def list_room_bookings(id: RoomId, service: RoomsServiceDep) -> list[BookingRead]:
    """Returns a list of all bookings for the room"""
    bookings = await service.list_room_bookings(id)
    return bookings


@router.get(
    path="/{id}/stats",
    response_model=RoomStats,
    status_code=status.HTTP_200_OK,
    summary="Get room statistics by ID",
    response_description="Returns a list of all statistics for the specified room",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Room not found"}},
)
async def get_room_stats(id: RoomId, service: RoomsServiceDep) -> RoomStats:
    """Returns a list of all statistics for the specified room"""
    stats = await service.get_room_stats(id)
    return stats


@router.patch(
    path="/{id}",
    response_model=RoomRead,
    status_code=status.HTTP_200_OK,
    summary="Update room by ID",
    response_description="Updates information about the specified room",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Room not found"},
        status.HTTP_409_CONFLICT: {"description": "A room with this name already exists"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def update_room(id: RoomId, room_update: RoomUpdate, service: RoomsServiceDep) -> RoomRead:
    """Updates information about the room"""
    updated_room = await service.update_room(id, room_update)
    return updated_room


@router.delete(
    path="/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete room by ID",
    response_description="Deletes the specified room",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Room not found"},
        status.HTTP_409_CONFLICT: {"description": "Room has bookings"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def delete_room(id: RoomId, service: RoomsServiceDep) -> dict[str, str]:
    """Deletes the specified room"""
    await service.delete_room(id)
    return {"detail": f"Room {id} deleted successfully"}
