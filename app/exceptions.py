"""Application exceptions."""


class RoomNotFoundError(Exception):
    """The requested room does not exist."""


class RoomNameConflictError(Exception):
    """A room with the requested name already exists."""
