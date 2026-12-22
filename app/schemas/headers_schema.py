"""Headers Module"""

from pydantic import BaseModel


class ReqHeaders(BaseModel):
    accept_encoding: str | None = None
    accept: str | None = None
    connection: str | None = None
    host: str | None = None
    user_agent: str | None = None
