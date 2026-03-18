from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.exceptions import USER_NOT_FOUND_EXCEPTION, USER_ALREADY_EXIST_EXCEPTION
from app.models.users import UserModel
from app.schemas import UserCreateSchema, UserUpdateSchema
from app.services.access_service import AccessService


class UserService:
    @classmethod
    async def get_by_id(cls, session: AsyncSession, account_id: UUID):
        stmt = select(UserModel).where(UserModel.id == account_id)
        return await session.scalar(stmt)

    @classmethod
    async def get_by_email(cls, session: AsyncSession, email: str):
        stmt = select(UserModel).where(UserModel.email == email)
        return await session.scalar(stmt)

    @classmethod
    async def create(cls, session: AsyncSession, account_data: UserCreateSchema):
        if await cls.get_by_email(session, account_data.email):
            raise USER_ALREADY_EXIST_EXCEPTION

        data = account_data.model_dump(exclude={"password", "repeat_password"})
        data["hashed_password"] = get_password_hash(account_data.password)
        new_account = UserModel(**data)
        session.add(new_account)
        await session.flush()
        await AccessService.attach_default_role(session, new_account.id)
        await session.commit()
        await session.refresh(new_account)
        return new_account

    @classmethod
    async def update(
        cls,
        session: AsyncSession,
        account_data: UserUpdateSchema,
        account_id: UUID,
    ):
        account = await cls.get_by_id(session, account_id)
        if account is None:
            raise USER_NOT_FOUND_EXCEPTION

        update_data = account_data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(account_data.password)
            del update_data["password"]
        if "repeat_password" in update_data:
            del update_data["repeat_password"]
        for key, value in update_data.items():
            if value != "":
                setattr(account, key, value)

        session.add(account)
        await session.commit()
        await session.refresh(account)
        return account

    @classmethod
    async def delete(cls, session: AsyncSession, account_id: UUID):
        account = await cls.get_by_id(session, account_id)
        if account is None:
            raise USER_NOT_FOUND_EXCEPTION

        stmt = (
            update(UserModel)
            .where(UserModel.id == account.id)
            .values(is_active=False)
        )

        await session.execute(stmt)
        await session.commit()
        return {"ok": True}
