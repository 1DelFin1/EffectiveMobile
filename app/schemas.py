from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class UserBaseSchema(BaseModel):
    email: EmailStr = Field(max_length=255)
    name: str = Field(max_length=50)
    surname: str = Field(max_length=50)
    patronymic: str = Field(max_length=50)
    birthday: date | None = None


class UserCreateSchema(UserBaseSchema):
    password: str = Field(max_length=40)
    repeat_password: str = Field(max_length=40)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.repeat_password:
            raise ValueError("Пароли не совпадают")
        return self


class UserLoginSchema(BaseModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(max_length=40)


class UserUpdateSchema(BaseModel):
    email: EmailStr | None = None
    name: str | None = None
    surname: str | None = None
    patronymic: str | None = None
    birthday: date | None = None
    password: str | None = None
    repeat_password: str | None = None

    @model_validator(mode="after")
    def validate_password_update(self):
        if self.password is None and self.repeat_password is None:
            return self
        if self.password != self.repeat_password:
            raise ValueError("Пароли не совпадают")
        return self


class UserOutSchema(UserBaseSchema):
    id: UUID
    is_active: bool
    is_superuser: bool

    model_config = ConfigDict(from_attributes=True)


class UserInDBSchema(UserBaseSchema):
    id: UUID
    hashed_password: str
    is_active: bool
    is_superuser: bool

    model_config = ConfigDict(from_attributes=True)


class PermissionCreateSchema(BaseModel):
    resource: str = Field(min_length=1, max_length=100)
    action: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=255)


class PermissionOutSchema(PermissionCreateSchema):
    id: UUID

    model_config = ConfigDict(from_attributes=True)


class RoleCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=255)


class RoleOutSchema(RoleCreateSchema):
    id: UUID

    model_config = ConfigDict(from_attributes=True)


class RolePermissionUpdateSchema(BaseModel):
    permission_ids: list[UUID] = Field(default_factory=list)


class UserRoleUpdateSchema(BaseModel):
    role_ids: list[UUID] = Field(default_factory=list)


class RoleWithPermissionsSchema(RoleOutSchema):
    permissions: list[PermissionOutSchema] = Field(default_factory=list)


class UserRolesSchema(BaseModel):
    user_id: UUID
    roles: list[RoleOutSchema] = Field(default_factory=list)


class MockDocumentCreateSchema(BaseModel):
    title: str = Field(min_length=1, max_length=255)
