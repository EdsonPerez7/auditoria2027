"""Controlador MVC: Integracion Wazuh SIEM / Auditoria Continua."""

from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.application.asset_risk_wazuh_use_cases import WazuhSyncUseCases
from app.infrastructure.database.models import UserModel
from app.presentation.dependencies import get_current_user, get_wazuh_uc, require_roles
from app.presentation.views.response import ApiResponseView

wazuh_router = APIRouter(prefix="/wazuh", tags=["Wazuh Auditoria Continua"])


@wazuh_router.get("/health")
async def wazuh_health(
    _: UserModel = Depends(get_current_user),
    uc: WazuhSyncUseCases = Depends(get_wazuh_uc),
):
    return ApiResponseView.ok(await uc.health_check())


@wazuh_router.post("/sync")
async def sync_wazuh(
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR")),
    uc: WazuhSyncUseCases = Depends(get_wazuh_uc),
):
    return ApiResponseView.ok(await uc.sync_from_wazuh(actor))


@wazuh_router.get("/agents")
async def list_agents(
    _: UserModel = Depends(get_current_user),
    uc: WazuhSyncUseCases = Depends(get_wazuh_uc),
):
    items = await uc.list_agents()
    return ApiResponseView.ok(items, meta={"total": len(items)})


@wazuh_router.get("/alerts")
async def list_alerts(
    limit: int = Query(default=50, ge=1, le=200),
    severity_code: Optional[str] = Query(default=None),
    control_code: Optional[str] = Query(default=None),
    _: UserModel = Depends(get_current_user),
    uc: WazuhSyncUseCases = Depends(get_wazuh_uc),
):
    items = await uc.list_alerts(
        limit=limit, severity_code=severity_code, control_code=control_code
    )
    return ApiResponseView.ok(items, meta={"total": len(items)})


@wazuh_router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: int,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR")),
    uc: WazuhSyncUseCases = Depends(get_wazuh_uc),
):
    return ApiResponseView.ok(await uc.acknowledge_alert(alert_id, actor))

