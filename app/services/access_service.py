from uuid import UUID

from sqlalchemy import select, delete, exists
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import (
    ROLE_ALREADY_EXISTS_EXCEPTION,
    PERMISSION_ALREADY_EXISTS_EXCEPTION,
    ACCESS_ENTITY_NOT_FOUND_EXCEPTION,
)
from app.models.access import (
    RoleModel,
    PermissionModel,
    RolePermissionModel,
    UserRoleModel,
)
from app.models.users import UserModel
from app.schemas import PermissionCreateSchema, RoleCreateSchema


class AccessService:
    DEFAULT_ROLE_NAME = "user"

    @classmethod
    async def list_permissions(cls, session: AsyncSession):
        stmt = select(PermissionModel).order_by(PermissionModel.resource, PermissionModel.action)
        result = await session.scalars(stmt)
        return list(result.all())

    @classmethod
    async def list_roles(cls, session: AsyncSession):
        stmt = select(RoleModel).order_by(RoleModel.name)
        result = await session.scalars(stmt)
        return list(result.all())

    @classmethod
    async def get_role_by_id(cls, session: AsyncSession, role_id: UUID):
        stmt = select(RoleModel).where(RoleModel.id == role_id)
        return await session.scalar(stmt)

    @classmethod
    async def get_permission_by_id(cls, session: AsyncSession, permission_id: UUID):
        stmt = select(PermissionModel).where(PermissionModel.id == permission_id)
        return await session.scalar(stmt)

    @classmethod
    async def get_role_by_name(cls, session: AsyncSession, role_name: str):
        stmt = select(RoleModel).where(RoleModel.name == role_name)
        return await session.scalar(stmt)

    @classmethod
    async def create_permission(cls, session: AsyncSession, payload: PermissionCreateSchema):
        existing = await session.scalar(
            select(PermissionModel).where(
                PermissionModel.resource == payload.resource,
                PermissionModel.action == payload.action,
            )
        )
        if existing:
            raise PERMISSION_ALREADY_EXISTS_EXCEPTION

        permission = PermissionModel(**payload.model_dump())
        session.add(permission)
        await session.commit()
        await session.refresh(permission)
        return permission

    @classmethod
    async def create_role(cls, session: AsyncSession, payload: RoleCreateSchema):
        existing = await cls.get_role_by_name(session, payload.name)
        if existing:
            raise ROLE_ALREADY_EXISTS_EXCEPTION

        role = RoleModel(**payload.model_dump())
        session.add(role)
        await session.commit()
        await session.refresh(role)
        return role

    @classmethod
    async def get_role_permissions(cls, session: AsyncSession, role_id: UUID):
        stmt = (
            select(PermissionModel)
            .join(RolePermissionModel, PermissionModel.id == RolePermissionModel.permission_id)
            .where(RolePermissionModel.role_id == role_id)
            .order_by(PermissionModel.resource, PermissionModel.action)
        )
        result = await session.scalars(stmt)
        return list(result.all())

    @classmethod
    async def set_role_permissions(
        cls,
        session: AsyncSession,
        role_id: UUID,
        permission_ids: list[UUID],
    ):
        unique_permission_ids = list(set(permission_ids))
        if unique_permission_ids:
            existing_permissions = await session.scalars(
                select(PermissionModel.id).where(PermissionModel.id.in_(unique_permission_ids))
            )
            existing_ids = set(existing_permissions.all())
            if len(existing_ids) != len(unique_permission_ids):
                raise ACCESS_ENTITY_NOT_FOUND_EXCEPTION

        await session.execute(
            delete(RolePermissionModel).where(RolePermissionModel.role_id == role_id)
        )
        for permission_id in unique_permission_ids:
            session.add(RolePermissionModel(role_id=role_id, permission_id=permission_id))
        await session.commit()

    @classmethod
    async def get_user_roles(cls, session: AsyncSession, user_id: UUID):
        stmt = (
            select(RoleModel)
            .join(UserRoleModel, RoleModel.id == UserRoleModel.role_id)
            .where(UserRoleModel.user_id == user_id)
            .order_by(RoleModel.name)
        )
        result = await session.scalars(stmt)
        return list(result.all())

    @classmethod
    async def set_user_roles(cls, session: AsyncSession, user_id: UUID, role_ids: list[UUID]):
        unique_role_ids = list(set(role_ids))
        if unique_role_ids:
            existing_roles = await session.scalars(
                select(RoleModel.id).where(RoleModel.id.in_(unique_role_ids))
            )
            existing_ids = set(existing_roles.all())
            if len(existing_ids) != len(unique_role_ids):
                raise ACCESS_ENTITY_NOT_FOUND_EXCEPTION

        await session.execute(delete(UserRoleModel).where(UserRoleModel.user_id == user_id))
        for role_id in unique_role_ids:
            session.add(UserRoleModel(user_id=user_id, role_id=role_id))
        await session.commit()

    @classmethod
    async def attach_default_role(cls, session: AsyncSession, user_id: UUID):
        default_role = await cls.get_role_by_name(session, cls.DEFAULT_ROLE_NAME)
        if default_role is None:
            return

        relation_exists_stmt = select(
            exists().where(
                UserRoleModel.user_id == user_id,
                UserRoleModel.role_id == default_role.id,
            )
        )
        exists_row = await session.scalar(relation_exists_stmt)
        if exists_row:
            return
        session.add(UserRoleModel(user_id=user_id, role_id=default_role.id))

    @classmethod
    async def has_permission(
        cls,
        session: AsyncSession,
        user: UserModel,
        resource: str,
        action: str,
    ) -> bool:
        if not user.is_active:
            return False

        stmt = (
            select(PermissionModel.id)
            .join(RolePermissionModel, PermissionModel.id == RolePermissionModel.permission_id)
            .join(RoleModel, RoleModel.id == RolePermissionModel.role_id)
            .join(UserRoleModel, UserRoleModel.role_id == RoleModel.id)
            .where(
                UserRoleModel.user_id == user.id,
                PermissionModel.resource == resource,
                PermissionModel.action == action,
            )
            .limit(1)
        )
        permission_id = await session.scalar(stmt)
        return permission_id is not None
