"""Controladores MVC: Dashboard Ejecutivo, Analista IA (Groq) y Reportes PDF."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from app.application.ai_report_use_cases import AiAnalystUseCases, DashboardAndReportUseCases
from app.infrastructure.database.models import UserModel
from app.presentation.dependencies import (
    get_ai_uc,
    get_current_user,
    get_dashboard_report_uc,
    require_roles,
)
from app.presentation.schemas.requests import AssistRiskAIRequest, GenerateReportRequest
from app.presentation.views.response import ApiResponseView

dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard Ejecutivo"])
ai_router = APIRouter(prefix="/ai", tags=["Analista IA (Groq)"])
report_router = APIRouter(prefix="/reports", tags=["Reportes de Auditoria"])


@dashboard_router.get("")
async def get_dashboard(
    _: UserModel = Depends(get_current_user),
    uc: DashboardAndReportUseCases = Depends(get_dashboard_report_uc),
):
    return ApiResponseView.ok(await uc.get_dashboard())


@ai_router.post("/analyze-alert/{alert_id}")
async def analyze_alert(
    alert_id: int,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR", "RISK_OWNER")),
    uc: AiAnalystUseCases = Depends(get_ai_uc),
):
    return ApiResponseView.ok(await uc.analyze_wazuh_alert(alert_id, actor))


@ai_router.post("/assist-risk")
async def assist_risk(
    body: AssistRiskAIRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR", "RISK_OWNER")),
    uc: AiAnalystUseCases = Depends(get_ai_uc),
):
    return ApiResponseView.ok(
        await uc.assist_risk_assessment(
            asset_id=body.asset_id,
            threat_description=body.threat_description,
            vulnerability_description=body.vulnerability_description,
            actor=actor,
        )
    )


@ai_router.post("/recommend-control/{control_code}")
async def recommend_control(
    control_code: str,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR")),
    uc: AiAnalystUseCases = Depends(get_ai_uc),
):
    return ApiResponseView.ok(await uc.recommend_control_remediation(control_code, actor))


@ai_router.get("/analyses")
async def list_analyses(
    alert_id: Optional[int] = Query(default=None),
    control_id: Optional[int] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    _: UserModel = Depends(get_current_user),
    uc: AiAnalystUseCases = Depends(get_ai_uc),
):
    items = await uc.list_analyses(alert_id=alert_id, control_id=control_id, limit=limit)
    return ApiResponseView.ok(items, meta={"total": len(items)})


@report_router.get("")
async def list_reports(
    _: UserModel = Depends(get_current_user),
    uc: DashboardAndReportUseCases = Depends(get_dashboard_report_uc),
):
    items = await uc.list_reports()
    return ApiResponseView.ok(items, meta={"total": len(items)})


@report_router.post("/generate-pdf")
async def generate_report_pdf(
    body: GenerateReportRequest,
    actor: UserModel = Depends(require_roles("ADMIN", "AUDITOR")),
    uc: DashboardAndReportUseCases = Depends(get_dashboard_report_uc),
):
    record, pdf_bytes = await uc.generate_executive_report(
        title=body.title,
        include_ai_summary=body.include_ai_summary,
        actor=actor,
    )
    filename = f"informe_auditoria_iso27001_{record.id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Audit-Report-Id": str(record.id),
        },
    )

