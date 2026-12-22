"""Cookie schemas."""

from typing import Literal

from pydantic import BaseModel


class AppCookies(BaseModel):
    theme: Literal["light", "dark"] = "light"
    language: Literal["en", "fr"] = "en"
