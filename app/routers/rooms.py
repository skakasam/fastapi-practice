"""Rooms API router for the FastAPI application"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.dependencies import RoomsServiceDep
from app.exceptions import RoomHasBookingsError, RoomNameConflictError, RoomNotFoundError
from app.schemas.room import RoomCreate, RoomQuery, RoomRead, RoomUpdate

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
        status.HTTP_409_CONFLICT: {
            "description": "A room with this name already exists",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def create_room(room_input: RoomCreate, service: RoomsServiceDep) -> RoomRead:
    """Creates a new room"""

    try:
        created_room = await service.create_room(room_input)
        return created_room
    except RoomNameConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@router.get(
    path="/{id}",
    response_model=RoomRead,
    status_code=status.HTTP_200_OK,
    summary="Get room by ID",
    response_description="Returns information about the specified room",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Room not found",
        }
    },
)
async def get_room(id: RoomId, service: RoomsServiceDep) -> RoomRead:
    """Returns information about the room"""

    try:
        room = await service.get_room(id)
        return room
    except RoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@router.patch(
    path="/{id}",
    response_model=RoomRead,
    status_code=status.HTTP_200_OK,
    summary="Update room by ID",
    response_description="Updates information about the specified room",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Room not found",
        },
        status.HTTP_409_CONFLICT: {
            "description": "A room with this name already exists",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def update_room(
    id: RoomId, room_update: RoomUpdate, service: RoomsServiceDep
) -> RoomRead:
    """Updates information about the room"""
    try:
        updated_room = await service.update_room(id, room_update)
        return updated_room
    except RoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except RoomNameConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@router.delete(
    path="/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete room by ID",
    response_description="Deletes the specified room",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Room not found",
        },
        status.HTTP_409_CONFLICT: {"description": "Room has bookings"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def delete_room(id: RoomId, service: RoomsServiceDep) -> dict[str, str]:
    """Deletes the specified room"""

    try:
        await service.delete_room(id)
        return {"detail": f"Room {id} deleted successfully"}
    except RoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except RoomHasBookingsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
