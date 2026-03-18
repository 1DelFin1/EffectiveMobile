from uuid import UUID

from fastapi import APIRouter, Depends, Response

from app.api.deps import SessionDep, get_current_active_auth_user, require_permission
from app.exceptions import USER_NOT_FOUND_EXCEPTION
from app.schemas import UserUpdateSchema, UserInDBSchema, UserOutSchema
from app.services import UserService


users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.get(
    "/me",
    response_model=UserOutSchema,
    dependencies=[Depends(require_permission("users", "read_self"))],
)
async def get_current_user(
    user_data: UserInDBSchema = Depends(get_current_active_auth_user),
):
    return user_data


@users_router.patch(
    "/me",
    response_model=UserOutSchema,
    dependencies=[Depends(require_permission("users", "update_self"))],
)
async def update_current_user(
    session: SessionDep,
    user_data: UserUpdateSchema,
    current_user: UserInDBSchema = Depends(get_current_active_auth_user),
):
    return await UserService.update(session, user_data, current_user.id)


@users_router.delete(
    "/me",
    dependencies=[Depends(require_permission("users", "delete_self"))],
)
async def delete_current_user(
    session: SessionDep,
    response: Response,
    current_user: UserInDBSchema = Depends(get_current_active_auth_user),
):
    await UserService.delete(session, current_user.id)
    response.delete_cookie("token")
    return {"ok": True}


@users_router.get(
    "/{user_id}",
    response_model=UserOutSchema,
    dependencies=[Depends(require_permission("users", "read_any"))],
)
async def get_user_by_id(session: SessionDep, user_id: UUID):
    user = await UserService.get_by_id(session, user_id)
    if user is None:
        raise USER_NOT_FOUND_EXCEPTION
    return user


@users_router.patch(
    "/{user_id}",
    response_model=UserOutSchema,
    dependencies=[Depends(require_permission("users", "update_any"))],
)
async def update_user(session: SessionDep, user_data: UserUpdateSchema, user_id: UUID):
    user = await UserService.update(session, user_data, user_id)
    return user


@users_router.delete(
    "/{user_id}",
    dependencies=[Depends(require_permission("users", "delete_any"))],
)
async def delete_user(session: SessionDep, user_id: UUID):
    user = await UserService.delete(session, user_id)
    return user
