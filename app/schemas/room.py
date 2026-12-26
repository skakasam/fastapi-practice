"""Room API schemas."""

from typing import Annotated

from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.domain.room import RoomType
from app.settings import get_settings

settings = get_settings()
MIN_NAME_LENGTH = settings.config.min_name_length
MAX_NAME_LENGTH = settings.config.max_name_length
MIN_PRICE = settings.config.min_price
MAX_PRICE = settings.config.max_price

RoomId = Annotated[
    int,
    Field(
        ...,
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
        title="Bathrooms",
        description="Number of bathrooms",
    ),
]

RoomTypeValue = Annotated[
    RoomType,
    Field(
        ...,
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
        title="Price per night",
        description="Price per night for the room",
    ),
]


class RoomBase(BaseModel):
    """Base schema for rooms."""

    name: RoomName
    bedrooms: Bedrooms
    bathrooms: Bathrooms
    room_type: RoomTypeValue
    price_per_night: RoomPrice


class RoomCreate(RoomBase):
    """Room creation schema."""


class RoomRead(RoomBase):
    """Room public schema."""

    id: RoomId


class RoomStats(RoomRead):
    """Room statistics schema."""

    total_bookings: int
    total_guests: int


class RoomUpdate(BaseModel):
    """Room update schema."""

    name: RoomName | None = None
    bedrooms: Bedrooms | None = None
    bathrooms: Bathrooms | None = None
    room_type: RoomTypeValue | None = None
    price_per_night: RoomPrice | None = None

    @field_validator(
        "name",
        "bedrooms",
        "bathrooms",
        "room_type",
        "price_per_night",
        mode="before",
    )
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("omit the field to leave it unchanged; null is not allowed")
        return value


SearchQuery = Annotated[
    str,
    StringConstraints(to_lower=True, min_length=MIN_NAME_LENGTH, max_length=MAX_NAME_LENGTH),
]

MinPriceQuery = Annotated[int, Field(ge=MIN_PRICE, le=MAX_PRICE)]

MaxPriceQuery = Annotated[int, Field(ge=MIN_PRICE, le=MAX_PRICE)]


class RoomQuery(BaseModel):
    """Query parameters for filtering rooms by name, type and price."""

    limit: int = Field(
        default=10,
        ge=1,
        le=100,
        title="Limit",
        description="Maximum number of rooms to return",
    )
    page: int = Field(
        default=1,
        ge=1,
        title="Page",
        description="Page number for pagination",
    )
    search: SearchQuery | None = Field(
        default=None,
        title="Search",
        examples=["Lakefront Apartment", "Cozy Brick Studio"],
        description="Filter rooms by name",
    )
    room_type: RoomType | None = Field(
        default=None,
        title="Room type",
        examples=["apartment", "condo", "house", "studio", "villa"],
        description="Filter rooms by type",
    )
    min_price: MinPriceQuery | None = Field(
        default=None,
        title="Minimum price",
        examples=[MIN_PRICE, MAX_PRICE],
        description="Filter rooms by minimum price",
    )
    max_price: MaxPriceQuery | None = Field(
        default=None,
        title="Maximum price",
        examples=[MIN_PRICE, MAX_PRICE],
        description="Filter rooms by maximum price",
    )
    has_bookings: bool | None = Field(
        default=None,
        title="Has Bookings",
        description="Filter rooms by whether they have bookings or not",
    )

    @field_validator("room_type", mode="before")
    @classmethod
    def normalize_room_type(cls, value):
        return value.lower() if isinstance(value, str) else value

    @model_validator(mode="after")
    def check_price_range(self):
        min_price = self.min_price
        max_price = self.max_price
        if min_price is not None and max_price is not None and min_price > max_price:
            raise ValueError("min_price cannot be greater than max_price")
        return self
