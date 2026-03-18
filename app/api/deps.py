from typing import Annotated, AsyncGenerator
from uuid import UUID

from jwt.exceptions import InvalidTokenError

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.utils import JWTAuthenticator
from app.core.database import async_session_factory
from app.exceptions import USER_UNAUTHORIZED_EXCEPTION, INVALID_TOKEN_EXCEPTION, PERMISSION_DENIED_EXCEPTION
from app.services import UserService
from app.services.access_service import AccessService


async def get_session() -> AsyncGenerator:
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_current_active_auth_user(request: Request, session: SessionDep):
    token = request.cookies.get("token")
    if not token:
        raise USER_UNAUTHORIZED_EXCEPTION

    try:
        payload = JWTAuthenticator.decode_jwt_token(token)
    except InvalidTokenError:
        raise INVALID_TOKEN_EXCEPTION

    user_id = payload.get("sub")
    email = payload.get("email")

    user = None
    if user_id:
        try:
            user = await UserService.get_by_id(session, UUID(user_id))
        except ValueError:
            raise INVALID_TOKEN_EXCEPTION
    if not user and email:
        user = await UserService.get_by_email(session, email)
    if not user or not user.is_active:
        raise USER_UNAUTHORIZED_EXCEPTION
    return user


def require_permission(resource: str, action: str):
    async def permission_checker(
        session: SessionDep,
        user=Depends(get_current_active_auth_user),
    ):
        has_permission = await AccessService.has_permission(session, user, resource, action)
        if not has_permission:
            raise PERMISSION_DENIED_EXCEPTION
        return user

    return permission_checker
