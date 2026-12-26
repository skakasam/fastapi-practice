"""User table model."""

from typing import TYPE_CHECKING, Annotated

from pydantic import EmailStr
from pydantic_extra_types.phone_numbers import PhoneNumber
from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.settings import get_settings

if TYPE_CHECKING:
    from app.models.booking import Booking

settings = get_settings()

MIN_NAME_LENGTH = settings.config.min_name_length
MAX_NAME_LENGTH = settings.config.max_name_length
EMAIL_ID_GLOB = "?*@?*.?*"
PHONE_NO_GLOB = "tel:+1-[0-9][0-9][0-9]-[0-9][0-9][0-9]-[0-9][0-9][0-9][0-9]"

UserId = Annotated[
    int | None,
    Field(
        default=None,
        primary_key=True,
        title="ID",
        description="Unique identifier for the user",
    ),
]

UserName = Annotated[
    str,
    Field(
        ...,
        nullable=False,
        min_length=MIN_NAME_LENGTH,
        max_length=MAX_NAME_LENGTH,
        sa_column_args=(
            CheckConstraint(
                f"typeof(name) = 'text' "
                f"AND length(name) BETWEEN {MIN_NAME_LENGTH} AND {MAX_NAME_LENGTH}",
                name="ck_user_name_length",
            ),
        ),
        title="User Name",
        description="Name of the user",
    ),
]

UserEmail = Annotated[
    EmailStr,
    Field(
        ...,
        nullable=False,
        unique=True,
        index=True,
        sa_column_args=(
            CheckConstraint(
                f"typeof(email) = 'text' AND email GLOB '{EMAIL_ID_GLOB}'",
                name="ck_user_email_format",
            ),
        ),
        title="Email",
        description="Email address of the user",
    ),
]

UserPhone = Annotated[
    PhoneNumber,
    Field(
        ...,
        nullable=False,
        sa_column_args=(
            CheckConstraint(
                f"typeof(phone) = 'text' AND phone GLOB '{PHONE_NO_GLOB}'",
                name="ck_user_phone_format",
            ),
        ),
        title="Phone Number",
        description="Phone number of the user",
    ),
]


class User(SQLModel, table=True):
    """User model."""

    __tablename__ = "users"  # pyright: ignore[reportAssignmentType]

    id: UserId
    name: UserName
    email: UserEmail
    phone: UserPhone
    bookings: list["Booking"] = Relationship(back_populates="user", cascade_delete=False)
