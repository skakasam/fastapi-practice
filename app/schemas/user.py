"""User API schemas."""

from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, StringConstraints, field_validator
from pydantic_extra_types.phone_numbers import PhoneNumber

from app.settings import get_settings

settings = get_settings()

MIN_USERNAME_LENGTH = settings.config.min_name_length
MAX_USERNAME_LENGTH = settings.config.max_name_length

UserId = Annotated[
    int,
    Field(
        gt=0,
        title="User ID",
        description="Unique identifier for the user",
    ),
]

Username = Annotated[
    str,
    Field(
        min_length=MIN_USERNAME_LENGTH,
        max_length=MAX_USERNAME_LENGTH,
        title="Username",
        description="The user's username",
    ),
]

UserEmail = Annotated[
    EmailStr,
    Field(
        title="Email",
        description="The user's email address",
    ),
]

UserPhone = Annotated[
    PhoneNumber,
    Field(
        title="Phone Number",
        description="The user's phone number",
    ),
]


class UserBase(BaseModel):
    """Base schema for user."""

    name: Username
    email: UserEmail
    phone: UserPhone


class UserCreate(UserBase):
    """User creation schema."""


class UserRead(UserBase):
    """User read schema."""

    id: UserId


class UserUpdate(BaseModel):
    """User update schema."""

    name: Username | None = None
    email: UserEmail | None = None
    phone: UserPhone | None = None

    @field_validator("name", "email", "phone", mode="before")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("omit the field to leave it unchanged; null is not allowed")
        return value


SearchQuery = Annotated[
    str,
    StringConstraints(
        to_lower=True,
        min_length=MIN_USERNAME_LENGTH,
        max_length=MAX_USERNAME_LENGTH,
    ),
]

EmailQuery = Annotated[
    str,
    StringConstraints(
        to_lower=True,
        strip_whitespace=True,
    ),
]


class UserQuery(BaseModel):
    """Query parameters for filtering users by name, email, or phone."""

    limit: int = Field(
        default=10,
        ge=1,
        le=100,
        title="Limit",
        description="Maximum number of users to return",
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
        examples=["john", "john doe", "John Doe"],
        description="Filter users by name",
    )
    email: EmailQuery | None = Field(
        default=None,
        title="Email",
        examples=["john@example.com", "jane@example.com"],
        description="Filter users by email",
    )
    phone: UserPhone | None = Field(
        default=None,
        title="Phone",
        examples=["+11234567890", "+1-123-456-7890", "tel:+1-123-456-7890"],
        description="Filter users by phone number",
    )
    has_bookings: bool | None = Field(
        default=None,
        title="Has Bookings",
        description="Filter users by whether they have bookings or not",
    )
