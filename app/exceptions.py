"""Application exceptions."""


class DatabaseBusyError(Exception):
    """The database is temporarily unable to accept a write."""


class RoomNotFoundError(Exception):
    """The requested room does not exist."""


class RoomNameConflictError(Exception):
    """A room with the requested name already exists."""


class RoomHasBookingsError(Exception):
    """The room cannot be deleted while bookings reference it."""


class UserNotFoundError(Exception):
    """The requested user does not exist."""


class UserEmailConflictError(Exception):
    """A user with the requested email already exists."""


class UserHasBookingsError(Exception):
    """The user cannot be deleted while bookings reference it."""


class BookingNotFoundError(Exception):
    """The requested booking does not exist."""


class BookingConflictError(Exception):
    """A booking for the requested time period conflicts with an existing booking."""


class BookingDateRangeError(ValueError):
    """The booking checkout is not after check-in."""
