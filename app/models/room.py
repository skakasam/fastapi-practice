"""Room table model."""

from typing import TYPE_CHECKING, Annotated

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.domain.room import RoomType
from app.settings import get_settings

if TYPE_CHECKING:
    from app.models.booking import Booking

settings = get_settings()
MIN_NAME_LENGTH = settings.config.min_name_length
MAX_NAME_LENGTH = settings.config.max_name_length
MIN_PRICE = settings.config.min_price
MAX_PRICE = settings.config.max_price

RoomId = Annotated[
    int | None,
    Field(
        default=None,
        primary_key=True,
        title="ID",
        description="Unique identifier for the room",
    ),
]

RoomName = Annotated[
    str,
    Field(
        ...,
        min_length=MIN_NAME_LENGTH,
        max_length=MAX_NAME_LENGTH,
        unique=True,
        nullable=False,
        sa_column_args=(
            CheckConstraint(
                f"typeof(name) = 'text' "
                f"AND length(name) BETWEEN {MIN_NAME_LENGTH} AND {MAX_NAME_LENGTH}",
                name="ck_rooms_name_length",
            ),
        ),
        title="Name",
        description="Name of the room",
    ),
]

Bedrooms = Annotated[
    float,
    Field(
        ...,
        ge=0,
        multiple_of=0.5,
        nullable=False,
        sa_column_args=(
            CheckConstraint(
                "typeof(bedrooms) IN ('integer', 'real') AND bedrooms >= 0 "
                "AND abs(bedrooms - round(bedrooms * 2) / 2.0) <= 0.000000001",
                name="ck_rooms_bedrooms",
            ),
        ),
        title="Bedrooms",
        description="Number of bedrooms",
    ),
]

Bathrooms = Annotated[
    float,
    Field(
        ...,
        ge=0,
        multiple_of=0.5,
        nullable=False,
        sa_column_args=(
            CheckConstraint(
                "typeof(bathrooms) IN ('integer', 'real') AND bathrooms >= 0 "
                "AND abs(bathrooms - round(bathrooms * 2) / 2.0) <= 0.000000001",
                name="ck_rooms_bathrooms",
            ),
        ),
        title="Bathrooms",
        description="Number of bathrooms",
    ),
]

RoomTypeValue = Annotated[
    RoomType,
    Field(
        ...,
        nullable=False,
        index=True,
        sa_column_args=(
            CheckConstraint(
                "room_type IN (" + ", ".join(f"'{member.name}'" for member in RoomType) + ")",
                name="ck_rooms_room_type",
            ),
        ),
        title="Room type",
        description="Type of the room",
    ),
]

RoomPrice = Annotated[
    int,
    Field(
        ...,
        ge=MIN_PRICE,
        le=MAX_PRICE,
        nullable=False,
        sa_column_args=(
            CheckConstraint(
                f"typeof(price_per_night) = 'integer' "
                f"AND price_per_night BETWEEN {MIN_PRICE} AND {MAX_PRICE}",
                name="ck_rooms_price_per_night",
            ),
        ),
        title="Price per night",
        description="Price per night for the room",
    ),
]


class Room(SQLModel, table=True):
    """Room model."""

    __tablename__ = "rooms"  # pyright: ignore[reportAssignmentType]

    id: RoomId
    name: RoomName
    bedrooms: Bedrooms
    bathrooms: Bathrooms
    room_type: RoomTypeValue
    price_per_night: RoomPrice
    bookings: list["Booking"] = Relationship(back_populates="room", cascade_delete=False)
