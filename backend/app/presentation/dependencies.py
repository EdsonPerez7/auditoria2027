"""Composition Root (Inyeccion de Dependencias) y autenticacion RBAC."""

from typing import Callable

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.ai_report_use_cases import AiAnalystUseCases, DashboardAndReportUseCases
from app.application.asset_risk_wazuh_use_cases import AssetRiskUseCases, WazuhSyncUseCases
from app.application.core_use_cases import AuthUseCases, CatalogUseCases, IsoComplianceUseCases
from app.core.config import Settings, get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.infrastructure.database.models import UserModel
from app.infrastructure.database.session import get_db_session
from app.infrastructure.gateways.groq_gateway import GroqAIGateway
from app.infrastructure.gateways.pdf_renderer import ReportLabPDFRenderer
from app.infrastructure.gateways.wazuh_gateway import WazuhHttpGateway
from app.infrastructure.repositories.audit_repositories import (
    AiRepository,
    AssetRepository,
    CatalogRepository,
    IsoControlRepository,
    ReportRepository,
    RiskRepository,
    UserRepository,
    WazuhRepository,
)

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> UserModel:
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Token de autenticacion requerido.")
    try:
        payload = decode_access_token(credentials.credentials, settings)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise UnauthorizedError("Token JWT invalido o expirado.") from exc

    user = await UserRepository(session).get_by_id(user_id)
    if not user or not user.is_active:
        raise UnauthorizedError("Usuario inactivo o no encontrado.")
    return user


def require_roles(*allowed_roles: str) -> Callable:
    async def _checker(user: UserModel = Depends(get_current_user)) -> UserModel:
        if user.role.code not in allowed_roles:
            raise ForbiddenError(
                f"Accion restringida a roles: {', '.join(allowed_roles)}."
            )
        return user

    return _checker


def get_auth_uc(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> AuthUseCases:
    return AuthUseCases(UserRepository(session), settings)


def get_catalog_uc(session: AsyncSession = Depends(get_db_session)) -> CatalogUseCases:
    return CatalogUseCases(CatalogRepository(session))


def get_iso_uc(session: AsyncSession = Depends(get_db_session)) -> IsoComplianceUseCases:
    return IsoComplianceUseCases(
        IsoControlRepository(session),
        CatalogRepository(session),
        UserRepository(session),
    )


def get_asset_risk_uc(session: AsyncSession = Depends(get_db_session)) -> AssetRiskUseCases:
    return AssetRiskUseCases(
        AssetRepository(session),
        RiskRepository(session),
        IsoControlRepository(session),
        CatalogRepository(session),
        UserRepository(session),
    )


def get_wazuh_uc(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> WazuhSyncUseCases:
    return WazuhSyncUseCases(
        WazuhHttpGateway(settings),
        WazuhRepository(session),
        CatalogRepository(session),
        UserRepository(session),
        settings,
    )


def get_ai_uc(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> AiAnalystUseCases:
    return AiAnalystUseCases(
        GroqAIGateway(settings),
        AiRepository(session),
        CatalogRepository(session),
        WazuhRepository(session),
        AssetRepository(session),
        IsoControlRepository(session),
        UserRepository(session),
    )


def get_dashboard_report_uc(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> DashboardAndReportUseCases:
    iso_uc = get_iso_uc(session)
    asset_risk_uc = get_asset_risk_uc(session)
    return DashboardAndReportUseCases(
        iso_uc=iso_uc,
        asset_risk_uc=asset_risk_uc,
        wazuh_repo=WazuhRepository(session),
        risk_repo=RiskRepository(session),
        catalog_repo=CatalogRepository(session),
        report_repo=ReportRepository(session),
        ai_gateway=GroqAIGateway(settings),
        pdf_renderer=ReportLabPDFRenderer(),
        user_repo=UserRepository(session),
    )

