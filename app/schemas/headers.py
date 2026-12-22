"""Request header schemas."""

from pydantic import BaseModel


class RequestHeaders(BaseModel):
    accept_encoding: str | None = None
    accept: str | None = None
    connection: str | None = None
    host: str | None = None
    user_agent: str | None = None
