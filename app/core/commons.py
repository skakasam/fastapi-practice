"""Common constants and types for the Fast application."""

from enum import StrEnum

MAINTENANCE_MODE = False
MIN_NAME_LENGTH = 3
MAX_NAME_LENGTH = 100
MIN_PRICE = 100
MAX_PRICE = 1000


class RoomType(StrEnum):
    APARTMENT = "apartment"
    CONDO = "condo"
    HOUSE = "house"
    STUDIO = "studio"
    VILLA = "villa"
