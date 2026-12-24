"""General API router for the FastAPI application"""

from typing import Annotated

from fastapi import APIRouter, Cookie, Header, Request, Response, status

from app.core.utilities import curr_dttm_str
from app.schemas.cookies import AppCookies
from app.schemas.headers import RequestHeaders

router = APIRouter()


@router.get(
    path="/",
    status_code=status.HTTP_200_OK,
    summary="Get app information",
    response_description="Returns app information in user-preferred language",
)
def index(
    app_cookies: Annotated[AppCookies, Cookie()],
    req_headers: Annotated[RequestHeaders, Header()],
) -> dict[str, str]:
    """Returns a simple message with app information"""
    message = (
        "Une application FastAPI de pratique"
        if app_cookies.language == "fr"
        else "A practice FastAPI application"
    )

    return {
        "message": message,
        "timestamp": curr_dttm_str(),
        "user_agent": req_headers.user_agent or "",
    }


@router.get(
    path="/ping",
    status_code=status.HTTP_200_OK,
    summary="Ping the app",
    response_description="Returns the current app status and timestamp",
)
def ping(request: Request, response: Response) -> dict[str, str | list[str]]:
    """Returns a simple json with the current app state"""
    app_cookies = request.cookies
    req_headers = request.headers
    resp_headers = response.headers
    return {
        "message": "App is running",
        "timestamp": curr_dttm_str(),
        "app_cookies": [f"{key}={value}" for key, value in app_cookies.items()],
        "request_headers": [f"{key}={value}" for key, value in req_headers.items()],
        "response_headers": [f"{key}={value}" for key, value in resp_headers.items()],
    }
