"""User API router"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.dependencies import UsersServiceDep
from app.exceptions import UserEmailConflictError, UserHasBookingsError, UserNotFoundError
from app.schemas.user import UserCreate, UserQuery, UserRead, UserUpdate

router = APIRouter()

UserId = Annotated[int, Path(ge=1, description="The ID of the user")]


@router.get(
    path="",
    response_model=list[UserRead],
    status_code=status.HTTP_200_OK,
    summary="Get all users matching the search criteria",
    response_description="Returns a list of all users filtered by the specified search criteria",
)
async def get_users(
    params: Annotated[UserQuery, Query()], service: UsersServiceDep
) -> list[UserRead]:
    """Returns a list of all users"""

    users = await service.list_users(params)
    return users


@router.post(
    path="",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    response_description="Creates a new user and returns it",
    responses={
        status.HTTP_409_CONFLICT: {"description": "A user with this email already exists"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def create_user(user_input: UserCreate, service: UsersServiceDep) -> UserRead:
    """Creates a new user"""

    try:
        created_user = await service.create_user(user_input)
        return created_user
    except UserEmailConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get(
    path="/{id}",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
    response_description="Returns information about the specified user",
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found"}},
)
async def get_user(id: UserId, service: UsersServiceDep) -> UserRead:
    """Returns information about the user"""

    try:
        user = await service.get_user(id)
        return user
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch(
    path="/{id}",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    summary="Update user by ID",
    response_description="Updates information about the specified user",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "User not found"},
        status.HTTP_409_CONFLICT: {"description": "A user with this email already exists"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def update_user(id: UserId, user_update: UserUpdate, service: UsersServiceDep) -> UserRead:
    """Updates information about the user"""
    try:
        updated_user = await service.update_user(id, user_update)
        return updated_user
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except UserEmailConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.delete(
    path="/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete user by ID",
    response_description="Deletes the specified user",
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "User not found"},
        status.HTTP_409_CONFLICT: {"description": "User has bookings"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database is busy"},
    },
)
async def delete_user(id: UserId, service: UsersServiceDep) -> dict[str, str]:
    """Deletes the specified user"""

    try:
        await service.delete_user(id)
        return {"detail": f"User {id} deleted successfully"}
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except UserHasBookingsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
