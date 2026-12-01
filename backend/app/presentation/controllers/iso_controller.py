"""Controlador MVC: Controles ISO/IEC 27001:2022 Anexo A y Evidencias."""

from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.application.core_use_cases import IsoComplianceUseCases
from app.infrastructure.database.models import UserModel
from app.presentation.dependencies import get_current_user, get_iso_uc, require_roles
from app.presentation.schemas.requests import (
    AddControlEvidenceRequest,
    UpdateControlAssessmentRequest,
)
from app.presentation.views.response import ApiResponseView

iso_router = APIRouter(prefix="/iso-controls", tags=["ISO/IEC 27001:2022"])


@iso_router.get("")
async def list_controls(
    theme_code: Optional[str] = Query(default=None),
    status_code: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    automatable_only: bool = Query(default=False),
    _: UserModel = Depends(get_current_user),
    uc: IsoComplianceUseCases = Depends(get_iso_uc),
):
    items = await uc.list_controls(
        theme_code=theme_code,
        status_code=status_code,
        search=search,
        automatable_only=automatable_only,
    )
    return ApiResponseView.ok(items, meta={"total": len(items)})


@iso_router.get("/summary")
async def compliance_summary(
    _: UserModel = Depends(get_current_user),
    uc: IsoComplianceUseCases = Depends(get_iso_uc),
):
    return ApiResponseView.ok(await uc.get_compliance_summary())


@iso_router.get("/{control_code}")
async def get_control(
    control_code: str,
    _: UserModel = Depends(get_current_user),
    uc: IsoComplianceUseCases = Depends(get_iso_uc),
):
    return ApiResponseView.ok(await uc.get_control_detail(control_code))


@iso_router.put("/{control_code}/assessment")
async def update_assessment(
    control_code: str,
    body: UpdateControlAssessmentRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR")),
    uc: IsoComplianceUseCases = Depends(get_iso_uc),
):
    updated = await uc.update_assessment(
        control_code=control_code,
        status_code=body.status_code,
        notes=body.notes,
        justification_soa=body.justification_soa,
        actor=actor,
    )
    return ApiResponseView.ok(updated)


@iso_router.post("/{control_code}/evidences")
async def add_evidence(
    control_code: str,
    body: AddControlEvidenceRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR")),
    uc: IsoComplianceUseCases = Depends(get_iso_uc),
):
    created = await uc.add_evidence(
        control_code=control_code,
        title=body.title,
        description=body.description,
        reference_url=body.reference_url,
        evidence_type=body.evidence_type,
        actor=actor,
    )
    return ApiResponseView.ok(created, status_code=201)

