from datetime import timedelta, datetime, timezone
import jwt

from fastapi import Response

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import verify_password
from app.exceptions import INCORRECT_DATA_EXCEPTION
from app.schemas import UserLoginSchema
from app.services import UserService


class JWTAuthenticator:
    @staticmethod
    def create_jwt_token(
        payload: dict,
        key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
        expire_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        expire_timedelta: timedelta | None = None,
    ):
        to_encode = payload.copy()
        now = datetime.now(timezone.utc)
        if expire_timedelta:
            expire = now + expire_timedelta
        else:
            expire = now + timedelta(minutes=expire_minutes)

        to_encode.update(
            exp=expire,
            iat=now,
        )
        encoded = jwt.encode(to_encode, key, algorithm)
        return encoded

    @staticmethod
    def decode_jwt_token(
        payload,
        key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    ):
        return jwt.decode(payload, key, algorithms=[algorithm])


class Authorization:
    @staticmethod
    async def login(
        session: AsyncSession,
        payload: UserLoginSchema,
        response: Response,
    ):
        user = await UserService.get_by_email(session, payload.email)
        if not user:
            raise INCORRECT_DATA_EXCEPTION
        if not user.is_active:
            raise INCORRECT_DATA_EXCEPTION
        if not verify_password(payload.password, user.hashed_password):
            raise INCORRECT_DATA_EXCEPTION

        user_data = {
            "sub": str(user.id),
            "id": str(user.id),
            "name": user.name,
            "email": user.email,
            "birthday": str(user.birthday.isoformat()) if user.birthday else None,
        }

        token = JWTAuthenticator.create_jwt_token(user_data)
        response.set_cookie(
            key="token",
            value=token,
            max_age=int(timedelta(days=7).total_seconds()),
            httponly=True,
            secure=settings.IS_PROD,
            samesite="lax",
        )
