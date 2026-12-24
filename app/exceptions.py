"""Application exceptions."""


class RoomNotFoundError(Exception):
    """The requested room does not exist."""


class RoomNameConflictError(Exception):
    """A room with the requested name already exists."""


class RoomHasBookingsError(Exception):
    """The room cannot be deleted while bookings reference it."""


class DatabaseBusyError(Exception):
    """The database is temporarily unable to accept a write."""


class BookingNotFoundError(Exception):
    """The requested booking does not exist."""


class BookingConflictError(Exception):
    """A booking for the requested time period conflicts with an existing booking."""


class BookingDateRangeError(ValueError):
    """The booking checkout is not after check-in."""
