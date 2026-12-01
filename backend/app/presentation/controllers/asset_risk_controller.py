"""Controladores MVC: Inventario de Activos y Matriz de Riesgos ISO 27005."""

from fastapi import APIRouter, Depends

from app.application.asset_risk_wazuh_use_cases import AssetRiskUseCases
from app.infrastructure.database.models import UserModel
from app.presentation.dependencies import get_asset_risk_uc, get_current_user, require_roles
from app.presentation.schemas.requests import (
    CreateAssetRequest,
    CreateRiskRequest,
    UpdateRiskRequest,
)
from app.presentation.views.response import ApiResponseView

asset_router = APIRouter(prefix="/assets", tags=["Activos de Informacion"])
risk_router = APIRouter(prefix="/risks", tags=["Gestion de Riesgos"])


@asset_router.get("")
async def list_assets(
    _: UserModel = Depends(get_current_user),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    items = await uc.list_assets()
    return ApiResponseView.ok(items, meta={"total": len(items)})


@asset_router.post("")
async def create_asset(
    body: CreateAssetRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR", "RISK_OWNER")),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    created = await uc.create_asset(
        code=body.code,
        name=body.name,
        description=body.description,
        asset_type_code=body.asset_type_code,
        criticality_code=body.criticality_code,
        hostname_or_ip=body.hostname_or_ip,
        environment=body.environment,
        iso_control_codes=body.iso_control_codes,
        actor=actor,
    )
    return ApiResponseView.ok(created, status_code=201)


@asset_router.delete("/{asset_id}")
async def delete_asset(
    asset_id: int,
    actor: UserModel = Depends(require_roles("ADMIN", "RISK_OWNER")),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    await uc.delete_asset(asset_id, actor)
    return ApiResponseView.ok({"deleted": True, "asset_id": asset_id})


@risk_router.get("")
async def list_risks(
    _: UserModel = Depends(get_current_user),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    items = await uc.list_risks()
    return ApiResponseView.ok(items, meta={"total": len(items)})


@risk_router.get("/heatmap")
async def risk_heatmap(
    _: UserModel = Depends(get_current_user),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    return ApiResponseView.ok(await uc.get_risk_heatmap())


@risk_router.post("")
async def create_risk(
    body: CreateRiskRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR", "RISK_OWNER")),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    created = await uc.create_risk(
        code=body.code,
        title=body.title,
        threat_description=body.threat_description,
        vulnerability_description=body.vulnerability_description,
        asset_id=body.asset_id,
        inherent_likelihood=body.inherent_likelihood,
        inherent_impact=body.inherent_impact,
        residual_likelihood=body.residual_likelihood,
        residual_impact=body.residual_impact,
        treatment_code=body.treatment_code,
        treatment_plan=body.treatment_plan,
        iso_control_codes=body.iso_control_codes,
        actor=actor,
    )
    return ApiResponseView.ok(created, status_code=201)


@risk_router.patch("/{risk_id}")
async def update_risk(
    risk_id: int,
    body: UpdateRiskRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR", "RISK_OWNER")),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    updated = await uc.update_risk(risk_id, body.model_dump(exclude_unset=True), actor)
    return ApiResponseView.ok(updated)


@risk_router.delete("/{risk_id}")
async def delete_risk(
    risk_id: int,
    actor: UserModel = Depends(require_roles("ADMIN", "RISK_OWNER")),
    uc: AssetRiskUseCases = Depends(get_asset_risk_uc),
):
    await uc.delete_risk(risk_id, actor)
    return ApiResponseView.ok({"deleted": True, "risk_id": risk_id})

