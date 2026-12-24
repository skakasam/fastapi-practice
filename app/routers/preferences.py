"""Preferences API router for the FastAPI application"""

from fastapi import APIRouter, Response, status

from app.core.utilities import curr_dttm_str
from app.schemas.cookies import AppCookies

router = APIRouter()


@router.get(
    path="",
    status_code=status.HTTP_200_OK,
    summary="Set user preferences",
    response_description="Sets user preferences",
)
def set_preferences(response: Response) -> dict[str, str]:
    app_cookies = AppCookies(theme="light", language="fr")
    response.set_cookie(key="theme", value=app_cookies.theme)
    response.set_cookie(key="language", value=app_cookies.language)

    return {
        "message": "Preferences set",
        "timestamp": curr_dttm_str(),
    }


@router.delete(
    path="",
    status_code=status.HTTP_200_OK,
    summary="Delete user preferences",
    response_description="Deletes user preferences",
)
def delete_preferences(response: Response) -> dict[str, str]:
    response.delete_cookie(key="theme")
    response.delete_cookie(key="language")

    return {
        "message": "Preferences deleted",
        "timestamp": curr_dttm_str(),
    }
