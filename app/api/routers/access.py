from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.deps import SessionDep, require_permission
from app.exceptions import USER_NOT_FOUND_EXCEPTION, ACCESS_ENTITY_NOT_FOUND_EXCEPTION
from app.schemas import (
    PermissionOutSchema,
    PermissionCreateSchema,
    RoleCreateSchema,
    RoleOutSchema,
    RolePermissionUpdateSchema,
    UserRoleUpdateSchema,
    RoleWithPermissionsSchema,
    UserRolesSchema,
)
from app.services import AccessService, UserService


access_router = APIRouter(
    prefix="/access",
    tags=["access-rules"],
    dependencies=[Depends(require_permission("access_rules", "manage"))],
)


@access_router.get("/permissions", response_model=list[PermissionOutSchema])
async def list_permissions(session: SessionDep):
    return await AccessService.list_permissions(session)


@access_router.post("/permissions", response_model=PermissionOutSchema)
async def create_permission(session: SessionDep, payload: PermissionCreateSchema):
    return await AccessService.create_permission(session, payload)


@access_router.get("/roles", response_model=list[RoleOutSchema])
async def list_roles(session: SessionDep):
    return await AccessService.list_roles(session)


@access_router.post("/roles", response_model=RoleOutSchema)
async def create_role(session: SessionDep, payload: RoleCreateSchema):
    return await AccessService.create_role(session, payload)


@access_router.get("/roles/{role_id}/permissions", response_model=RoleWithPermissionsSchema)
async def get_role_permissions(session: SessionDep, role_id: UUID):
    role = await AccessService.get_role_by_id(session, role_id)
    if role is None:
        raise ACCESS_ENTITY_NOT_FOUND_EXCEPTION
    permissions = await AccessService.get_role_permissions(session, role_id)
    return RoleWithPermissionsSchema(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=permissions,
    )


@access_router.put("/roles/{role_id}/permissions")
async def set_role_permissions(
    session: SessionDep,
    role_id: UUID,
    payload: RolePermissionUpdateSchema,
):
    role = await AccessService.get_role_by_id(session, role_id)
    if role is None:
        raise ACCESS_ENTITY_NOT_FOUND_EXCEPTION
    await AccessService.set_role_permissions(session, role_id, payload.permission_ids)
    return {"ok": True}


@access_router.get("/users/{user_id}/roles", response_model=UserRolesSchema)
async def get_user_roles(session: SessionDep, user_id: UUID):
    user = await UserService.get_by_id(session, user_id)
    if user is None:
        raise USER_NOT_FOUND_EXCEPTION
    roles = await AccessService.get_user_roles(session, user_id)
    return UserRolesSchema(user_id=user_id, roles=roles)


@access_router.put("/users/{user_id}/roles")
async def set_user_roles(
    session: SessionDep,
    user_id: UUID,
    payload: UserRoleUpdateSchema,
):
    user = await UserService.get_by_id(session, user_id)
    if user is None:
        raise USER_NOT_FOUND_EXCEPTION
    await AccessService.set_user_roles(session, user_id, payload.role_ids)
    return {"ok": True}
