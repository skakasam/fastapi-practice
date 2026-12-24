"""Booking table model."""

from datetime import datetime
from typing import TYPE_CHECKING, Annotated

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.settings import get_settings

if TYPE_CHECKING:
    from app.models.room import Room

settings = get_settings()
MIN_NAME_LENGTH = settings.config.min_name_length
MAX_NAME_LENGTH = settings.config.max_name_length
DATETIME_PATTERN = (
    "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] "
    "[0-9][0-9]:[0-9][0-9]:[0-9][0-9]."
    "[0-9][0-9][0-9][0-9][0-9][0-9]"
)

BookingId = Annotated[
    int | None,
    Field(
        default=None,
        primary_key=True,
        title="ID",
        description="Unique identifier for the booking",
    ),
]

RoomId = Annotated[
    int,
    Field(
        ...,
        nullable=False,
        index=True,
        foreign_key="rooms.id",
        ondelete="RESTRICT",
        title="Room ID",
        description="Unique identifier for the room",
    ),
]

GuestName = Annotated[
    str,
    Field(
        ...,
        min_length=MIN_NAME_LENGTH,
        max_length=MAX_NAME_LENGTH,
        nullable=False,
        sa_column_args=(
            CheckConstraint(
                f"typeof(guest_name) = 'text' "
                f"AND length(guest_name) BETWEEN {MIN_NAME_LENGTH} AND {MAX_NAME_LENGTH}",
                name="ck_guest_name_length",
            ),
        ),
        title="Guest Name",
        description="Name of the guest for the booking",
    ),
]

CheckinDttm = Annotated[
    datetime,
    Field(
        ...,
        nullable=False,
        title="Check-in DateTime",
        description="Check-in date and time for the booking",
        regex=DATETIME_PATTERN,
        sa_column_args=(
            CheckConstraint(
                f"typeof(checkin_dttm) = 'text' AND checkin_dttm GLOB '{DATETIME_PATTERN}'",
                name="ck_checkin_dttm_valid",
            ),
        ),
    ),
]

CheckoutDttm = Annotated[
    datetime,
    Field(
        ...,
        nullable=False,
        title="Check-out DateTime",
        description="Check-out date and time for the booking",
        sa_column_args=(
            CheckConstraint(
                f"typeof(checkout_dttm) = 'text' "
                f"AND checkout_dttm GLOB '{DATETIME_PATTERN}' "
                f"AND checkout_dttm > checkin_dttm",
                name="ck_checkout_dttm_valid",
            ),
        ),
    ),
]


class Booking(SQLModel, table=True):
    """Booking model."""

    __tablename__ = "bookings"  # pyright: ignore[reportAssignmentType]

    id: BookingId
    room_id: RoomId
    guest_name: GuestName
    checkin_dttm: CheckinDttm
    checkout_dttm: CheckoutDttm
    room: "Room" = Relationship(back_populates="bookings")
