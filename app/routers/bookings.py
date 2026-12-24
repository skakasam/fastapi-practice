"""Bookings API router for the FastAPI application."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.dependencies import BookingServiceDep
from app.exceptions import (
    BookingConflictError,
    BookingDateRangeError,
    BookingNotFoundError,
    RoomNotFoundError,
)
from app.schemas.booking import BookingCreate, BookingQuery, BookingRead, BookingUpdate

router = APIRouter()

BookingId = Annotated[int, Path(ge=1, description="The ID of the booking")]


@router.get(
    path="",
    response_model=list[BookingRead],
    status_code=status.HTTP_200_OK,
    summary="Get all bookings matching the search criteria",
    response_description="Returns a list of all bookings filtered by the search criteria",
)
async def get_bookings(
    params: Annotated[BookingQuery, Query()], service: BookingServiceDep
) -> list[BookingRead]:
    """Returns a list of all bookings"""

    bookings = await service.list_bookings(params)
    return bookings


@router.post(
    path="",
    response_model=BookingRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new booking",
    response_description="Creates a new booking and returns it",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Room not found",
        },
        status.HTTP_409_CONFLICT: {
            "description": "A booking for the specified time slot already exists",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def create_booking(
    booking_input: BookingCreate,
    service: BookingServiceDep,
) -> BookingRead:
    """Creates a new booking"""

    try:
        new_booking = await service.create_booking(booking_input)
        return new_booking
    except RoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except BookingConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@router.get(
    path="/{id}",
    response_model=BookingRead,
    status_code=status.HTTP_200_OK,
    summary="Get booking by ID",
    response_description="Returns information about the specified booking",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Booking not found",
        }
    },
)
async def get_booking(id: BookingId, service: BookingServiceDep) -> BookingRead:
    """Returns information about the booking"""

    try:
        booking = await service.get_booking(id)
        return booking
    except BookingNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@router.patch(
    path="/{id}",
    response_model=BookingRead,
    status_code=status.HTTP_200_OK,
    summary="Update booking by ID",
    response_description="Updates information about the specified booking",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Room or Booking not found",
        },
        status.HTTP_409_CONFLICT: {
            "description": "A booking for the specified time slot already exists",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": "Invalid booking date range",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def update_booking(
    id: BookingId,
    booking_update: BookingUpdate,
    service: BookingServiceDep,
) -> BookingRead:
    """Updates information about the booking"""
    try:
        updated_booking = await service.update_booking(id, booking_update)
        return updated_booking
    except RoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except BookingNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except BookingDateRangeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
        ) from exc
    except BookingConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@router.delete(
    path="/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete booking by ID",
    response_description="Deletes the specified booking",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Booking not found",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def delete_booking(id: BookingId, service: BookingServiceDep) -> dict[str, str]:
    """Deletes the specified booking"""
    try:
        await service.delete_booking(id)
        return {"detail": f"Booking {id} deleted successfully"}
    except BookingNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
