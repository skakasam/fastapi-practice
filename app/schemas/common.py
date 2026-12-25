"""Common API schemas"""

from app.schemas.booking import BookingRead
from app.schemas.room import RoomBase
from app.schemas.user import UserBase


class BookingInfo(BookingRead):
    room: RoomBase | None
    user: UserBase | None
