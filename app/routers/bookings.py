"""Bookings API router"""

from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.dependencies import BookingServiceDep
from app.schemas.booking import BookingCreate, BookingQuery, BookingRead, BookingUpdate
from app.schemas.common import BookingInfo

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
        status.HTTP_404_NOT_FOUND: {"description": "User or Room not found"},
        status.HTTP_409_CONFLICT: {"description": "Booking for specified time slot already exists"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def create_booking(
    booking_input: BookingCreate,
    service: BookingServiceDep,
) -> BookingRead:
    """Creates a new booking"""
    new_booking = await service.create_booking(booking_input)
    return new_booking


@router.get(
    path="/{id}",
    response_model=BookingRead,
    status_code=status.HTTP_200_OK,
    summary="Get booking by ID",
    response_description="Returns information about the specified booking",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Booking not found"}},
)
async def get_booking(id: BookingId, service: BookingServiceDep) -> BookingRead:
    """Returns information about the booking"""
    booking = await service.get_booking(id)
    return booking


@router.get(
    path="/{id}/info",
    response_model=BookingInfo,
    status_code=status.HTTP_200_OK,
    summary="Get booking info by ID",
    response_description="Returns detailed information about the specified booking",
    responses={status.HTTP_404_NOT_FOUND: {"description": "Booking not found"}},
)
async def get_booking_info(id: BookingId, service: BookingServiceDep) -> BookingInfo:
    """Returns detailed information about the booking"""
    booking_info = await service.get_booking_info(id)
    return booking_info


@router.patch(
    path="/{id}",
    response_model=BookingRead,
    status_code=status.HTTP_200_OK,
    summary="Update booking by ID",
    response_description="Updates information about the specified booking",
    responses={
        status.HTTP_400_BAD_REQUEST: {"description": "Invalid booking date range"},
        status.HTTP_404_NOT_FOUND: {"description": "User, Room or Booking not found"},
        status.HTTP_409_CONFLICT: {"description": "Booking for specified time slot already exists"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def update_booking(
    id: BookingId,
    booking_update: BookingUpdate,
    service: BookingServiceDep,
) -> BookingRead:
    """Updates information about the booking"""
    updated_booking = await service.update_booking(id, booking_update)
    return updated_booking


@router.delete(
    path="/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete booking by ID",
    response_description="Deletes the specified booking",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Booking not found"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def delete_booking(id: BookingId, service: BookingServiceDep) -> dict[str, str]:
    """Deletes the specified booking"""
    await service.delete_booking(id)
    return {"detail": f"Booking {id} deleted successfully"}
