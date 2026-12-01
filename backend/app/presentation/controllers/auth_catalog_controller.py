"""Controladores MVC: Autenticacion, Usuarios y Catalogos SSOT."""

from fastapi import APIRouter, Depends

from app.application.core_use_cases import AuthUseCases, CatalogUseCases
from app.infrastructure.database.models import UserModel
from app.presentation.dependencies import (
    get_auth_uc,
    get_catalog_uc,
    get_current_user,
    require_roles,
)
from app.presentation.schemas.requests import LoginRequest, RegisterUserRequest
from app.presentation.views.response import ApiResponseView

auth_router = APIRouter(prefix="/auth", tags=["Autenticacion"])
catalog_router = APIRouter(prefix="/catalogs", tags=["Catalogos SSOT"])


@auth_router.post("/login")
async def login(body: LoginRequest, uc: AuthUseCases = Depends(get_auth_uc)):
    result = await uc.login(body.email, body.password)
    return ApiResponseView.ok(result)


@auth_router.get("/me")
async def me(user: UserModel = Depends(get_current_user)):
    return ApiResponseView.ok(AuthUseCases._serialize_user(user))


@auth_router.post("/users")
async def register_user(
    body: RegisterUserRequest,
    actor: UserModel = Depends(require_roles("ADMIN")),
    uc: AuthUseCases = Depends(get_auth_uc),
):
    created = await uc.register_user(
        email=body.email,
        full_name=body.full_name,
        password=body.password,
        role_code=body.role_code,
        actor=actor,
    )
    return ApiResponseView.ok(created, status_code=201)


@catalog_router.get("")
async def list_catalogs(
    _: UserModel = Depends(get_current_user),
    uc: CatalogUseCases = Depends(get_catalog_uc),
):
    return ApiResponseView.ok(await uc.get_all())

