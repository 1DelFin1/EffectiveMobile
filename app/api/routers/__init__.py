__all__ = ("users_router", "auth_router", "access_router", "business_router", "main_router")

from fastapi import APIRouter

from app.api.routers.access import access_router
from app.api.routers.users import users_router
from app.api.routers.auth import auth_router
from app.api.routers.business import business_router


main_router = APIRouter()
main_router.include_router(users_router)
main_router.include_router(auth_router)
main_router.include_router(access_router)
main_router.include_router(business_router)
