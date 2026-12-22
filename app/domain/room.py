"""Common constants and types for the Fast application."""

from enum import StrEnum


class RoomType(StrEnum):
    APARTMENT = "apartment"
    CONDO = "condo"
    HOUSE = "house"
    STUDIO = "studio"
    VILLA = "villa"
