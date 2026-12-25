"""Booking API schemas."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    Field,
    field_validator,
    model_validator,
)

from app.core.utilities import dttm_to_str
from app.exceptions import BadRequestError


def normalize_booking_datetime(value: datetime) -> datetime:
    if value.utcoffset() is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def validate_booking_date_range(checkin: datetime, checkout: datetime) -> None:
    if checkout <= checkin:
        raise BadRequestError(
            message="checkout_dttm must be after checkin_dttm",
            details={
                "checkin_dttm": dttm_to_str(checkin),
                "checkout_dttm": dttm_to_str(checkout),
            },
        )


BookingId = Annotated[
    int,
    Field(
        ...,
        title="ID",
        description="Unique identifier for the booking",
    ),
]

RoomId = Annotated[
    int,
    Field(
        ...,
        title="Room ID",
        description="Unique identifier for the room",
    ),
]

UserId = Annotated[
    int,
    Field(
        ...,
        title="User ID",
        description="Unique identifier for the user",
    ),
]

CheckinDttm = Annotated[
    datetime,
    AfterValidator(normalize_booking_datetime),
    Field(
        ...,
        title="Check-in DateTime",
        description="Check-in date and time; UTC is assumed when no offset is supplied",
    ),
]

CheckoutDttm = Annotated[
    datetime,
    AfterValidator(normalize_booking_datetime),
    Field(
        ...,
        title="Check-out DateTime",
        description="Check-out date and time; UTC is assumed when no offset is supplied",
    ),
]


class BookingBase(BaseModel):
    """Base schema for booking."""

    room_id: RoomId
    user_id: UserId
    checkin_dttm: CheckinDttm
    checkout_dttm: CheckoutDttm

    @model_validator(mode="after")
    def check_checkout_after_checkin(self):
        validate_booking_date_range(self.checkin_dttm, self.checkout_dttm)
        return self


class BookingCreate(BookingBase):
    """Booking creation schema."""


class BookingRead(BookingBase):
    """Booking public schema."""

    id: BookingId


class BookingUpdate(BaseModel):
    """Booking update schema."""

    room_id: RoomId | None = None
    user_id: UserId | None = None
    checkin_dttm: CheckinDttm | None = None
    checkout_dttm: CheckoutDttm | None = None

    @field_validator(
        "room_id",
        "user_id",
        "checkin_dttm",
        "checkout_dttm",
        mode="before",
    )
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("omit the field to leave it unchanged; null is not allowed")
        return value

    @model_validator(mode="after")
    def check_checkout_after_checkin(self):
        checkin = self.checkin_dttm
        checkout = self.checkout_dttm
        if checkout is not None and checkin is not None:
            validate_booking_date_range(checkin, checkout)
        return self


class BookingQuery(BaseModel):
    """Query parameters for filtering bookings by room ID and guest name."""

    limit: int = Field(
        default=10,
        ge=1,
        le=100,
        title="Limit",
        description="Maximum number of bookings to return",
    )
    page: int = Field(
        default=1,
        ge=1,
        title="Page",
        description="Page number for pagination",
    )
    room_id: int | None = Field(
        default=None,
        title="Room ID",
        examples=[1],
        description="Filter bookings by room ID",
    )
    user_id: int | None = Field(
        default=None,
        title="User ID",
        examples=[1],
        description="Filter bookings by user ID",
    )
    from_dttm: CheckinDttm | None = Field(
        default=None,
        title="From Date and Time",
        examples=["2026-12-06T00:00:00Z"],
        description="Filter bookings from this date and time; UTC is assumed without an offset",
    )
    to_dttm: CheckoutDttm | None = Field(
        default=None,
        title="To Date and Time",
        examples=["2026-12-10T23:59:59Z"],
        description="Filter bookings up to this date and time; UTC is assumed without an offset",
    )

    @model_validator(mode="after")
    def check_checkout_after_checkin(self):
        checkin = self.from_dttm
        checkout = self.to_dttm
        if (checkin and not checkout) or (checkout and not checkin):
            raise BadRequestError(
                message="Both from_dttm and to_dttm must be provided when querying by date range",
                details={
                    "from_dttm": dttm_to_str(checkin) if checkin else None,
                    "to_dttm": dttm_to_str(checkout) if checkout else None,
                },
            )

        if checkout and checkin and checkout <= checkin:
            raise BadRequestError(
                message="to_dttm must be after from_dttm",
                details={
                    "from_dttm": dttm_to_str(checkin),
                    "to_dttm": dttm_to_str(checkout),
                },
            )
        return self
