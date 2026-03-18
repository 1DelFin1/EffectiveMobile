from fastapi import APIRouter, Response, status

from app.api.deps import SessionDep
from app.api.utils import Authorization
from app.schemas import UserCreateSchema, UserLoginSchema, UserOutSchema
from app.services import UserService


auth_router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)


@auth_router.post("/register", response_model=UserOutSchema, status_code=status.HTTP_201_CREATED)
async def register(session: SessionDep, user_data: UserCreateSchema):
    return await UserService.create(session, user_data)


@auth_router.post("/login")
async def login(
    session: SessionDep,
    credentials: UserLoginSchema,
    response: Response,
):
    await Authorization.login(session, credentials, response)
    return {"message": "Logged in successfully", "ok": True}


@auth_router.post("/logout")
def logout(response: Response):
    response.delete_cookie("token")
    return {"message": "Successfully logged out", "ok": True}
