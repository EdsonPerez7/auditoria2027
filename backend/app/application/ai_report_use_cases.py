"""Casos de uso: Analista IA (Groq con prompts SSOT), Dashboard Ejecutivo y Reportes PDF."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from app.core.exceptions import NotFoundError
from app.domain.ports import IAIAnalyzerGateway, IPDFReportRenderer
from app.infrastructure.database.models import AiAnalysisModel, AuditReportModel, UserModel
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
from app.application.core_use_cases import IsoComplianceUseCases
from app.application.asset_risk_wazuh_use_cases import AssetRiskUseCases


class AiAnalystUseCases:
    def __init__(
        self,
        ai_gateway: IAIAnalyzerGateway,
        ai_repo: AiRepository,
        catalog_repo: CatalogRepository,
        wazuh_repo: WazuhRepository,
        asset_repo: AssetRepository,
        iso_repo: IsoControlRepository,
        user_repo: UserRepository,
    ):
        self.ai_gateway = ai_gateway
        self.ai_repo = ai_repo
        self.catalog_repo = catalog_repo
        self.wazuh_repo = wazuh_repo
        self.asset_repo = asset_repo
        self.iso_repo = iso_repo
        self.user_repo = user_repo

    async def analyze_wazuh_alert(self, alert_id: int, actor: UserModel) -> Dict[str, Any]:
        alert = await self.wazuh_repo.get_alert_by_id(alert_id)
        if not alert:
            raise NotFoundError(f"Alerta Wazuh {alert_id} no encontrada.")
        tpl = await self.catalog_repo.get_prompt_template_by_code("ANALYZE_WAZUH_ALERT")
        if not tpl:
            raise NotFoundError("Plantilla SSOT ANALYZE_WAZUH_ALERT no encontrada en BD.")

        context = {
            "rule_id": alert.rule_id,
            "rule_level": alert.rule_level,
            "rule_description": alert.rule_description,
            "rule_groups": ", ".join(g.group_name for g in alert.groups) or "ninguno",
            "agent_name": alert.agent.name,
            "agent_ip": alert.agent.ip or "N/A",
            "event_timestamp": alert.event_timestamp.isoformat(),
            "full_log": (alert.full_log or "Sin log adicional")[:1500],
            "mapped_controls": ", ".join(
                f"{m.control.code} ({m.control.title})" for m in alert.control_mappings
            )
            or "Sin mapeo automatico",
        }
        user_prompt = tpl.user_prompt_template.format(**context)
        output = await self.ai_gateway.analyze_json(tpl.system_prompt, user_prompt)

        saved = await self.ai_repo.save_analysis(
            AiAnalysisModel(
                prompt_template_id=tpl.id,
                requested_by_id=actor.id,
                alert_id=alert.id,
                model_used=output.model_used,
                input_context=context,
                structured_response=output.structured_response,
                prompt_tokens=output.prompt_tokens,
                completion_tokens=output.completion_tokens,
            )
        )
        await self.user_repo.log_action(actor.id, "AI_ANALYZE_ALERT", "wazuh_alert", str(alert_id))
        await self.ai_repo.session.commit()
        return self._serialize_analysis(saved, tpl.code)

    async def assist_risk_assessment(
        self,
        asset_id: int,
        threat_description: str,
        vulnerability_description: str,
        actor: UserModel,
    ) -> Dict[str, Any]:
        asset = await self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise NotFoundError(f"Activo {asset_id} no encontrado.")
        tpl = await self.catalog_repo.get_prompt_template_by_code("ASSIST_RISK_ASSESSMENT")
        if not tpl:
            raise NotFoundError("Plantilla SSOT ASSIST_RISK_ASSESSMENT no encontrada en BD.")

        context = {
            "asset_name": asset.name,
            "asset_type": asset.asset_type.name,
            "asset_criticality": asset.criticality.label,
            "asset_description": asset.description or "Sin descripcion adicional",
            "threat_description": threat_description,
            "vulnerability_description": vulnerability_description,
        }
        user_prompt = tpl.user_prompt_template.format(**context)
        output = await self.ai_gateway.analyze_json(tpl.system_prompt, user_prompt)

        saved = await self.ai_repo.save_analysis(
            AiAnalysisModel(
                prompt_template_id=tpl.id,
                requested_by_id=actor.id,
                model_used=output.model_used,
                input_context=context,
                structured_response=output.structured_response,
                prompt_tokens=output.prompt_tokens,
                completion_tokens=output.completion_tokens,
            )
        )
        await self.user_repo.log_action(actor.id, "AI_ASSIST_RISK", "asset", str(asset_id))
        await self.ai_repo.session.commit()
        return self._serialize_analysis(saved, tpl.code)

    async def recommend_control_remediation(self, control_code: str, actor: UserModel) -> Dict[str, Any]:
        ctrl = await self.iso_repo.get_by_code(control_code)
        if not ctrl:
            raise NotFoundError(f"Control ISO {control_code} no encontrado.")
        tpl = await self.catalog_repo.get_prompt_template_by_code("RECOMMEND_CONTROL_REMEDIATION")
        if not tpl:
            raise NotFoundError("Plantilla SSOT RECOMMEND_CONTROL_REMEDIATION no encontrada en BD.")

        alert_counts = await self.iso_repo.get_alert_counts_by_control()
        status_label = ctrl.assessment.status.label if ctrl.assessment and ctrl.assessment.status else "Sin Evaluar"
        context = {
            "control_code": ctrl.code,
            "control_title": ctrl.title,
            "theme_name": ctrl.theme.name,
            "control_description": ctrl.description,
            "current_status": status_label,
            "current_notes": (ctrl.assessment.notes if ctrl.assessment and ctrl.assessment.notes else "Ninguna"),
            "related_alerts_count": alert_counts.get(ctrl.id, 0),
        }
        user_prompt = tpl.user_prompt_template.format(**context)
        output = await self.ai_gateway.analyze_json(tpl.system_prompt, user_prompt)

        saved = await self.ai_repo.save_analysis(
            AiAnalysisModel(
                prompt_template_id=tpl.id,
                requested_by_id=actor.id,
                control_id=ctrl.id,
                model_used=output.model_used,
                input_context=context,
                structured_response=output.structured_response,
                prompt_tokens=output.prompt_tokens,
                completion_tokens=output.completion_tokens,
            )
        )
        await self.user_repo.log_action(actor.id, "AI_CONTROL_REMEDIATION", "iso_control", control_code)
        await self.ai_repo.session.commit()
        return self._serialize_analysis(saved, tpl.code)

    async def list_analyses(
        self, alert_id: Optional[int] = None, control_id: Optional[int] = None, limit: int = 20
    ) -> List[Dict[str, Any]]:
        rows = await self.ai_repo.list_analyses(alert_id=alert_id, control_id=control_id, limit=limit)
        return [self._serialize_analysis(r, r.prompt_template.code) for r in rows]

    @staticmethod
    def _serialize_analysis(a: AiAnalysisModel, template_code: str) -> Dict[str, Any]:
        return {
            "id": a.id,
            "template_code": template_code,
            "model_used": a.model_used,
            "alert_id": a.alert_id,
            "control_id": a.control_id,
            "response": a.structured_response,
            "tokens": {"prompt": a.prompt_tokens, "completion": a.completion_tokens},
            "created_at": a.created_at.isoformat(),
        }


class DashboardAndReportUseCases:
    def __init__(
        self,
        iso_uc: IsoComplianceUseCases,
        asset_risk_uc: AssetRiskUseCases,
        wazuh_repo: WazuhRepository,
        risk_repo: RiskRepository,
        catalog_repo: CatalogRepository,
        report_repo: ReportRepository,
        ai_gateway: IAIAnalyzerGateway,
        pdf_renderer: IPDFReportRenderer,
        user_repo: UserRepository,
    ):
        self.iso_uc = iso_uc
        self.asset_risk_uc = asset_risk_uc
        self.wazuh_repo = wazuh_repo
        self.risk_repo = risk_repo
        self.catalog_repo = catalog_repo
        self.report_repo = report_repo
        self.ai_gateway = ai_gateway
        self.pdf_renderer = pdf_renderer
        self.user_repo = user_repo

    async def get_dashboard(self) -> Dict[str, Any]:
        compliance = await self.iso_uc.get_compliance_summary()
        agents = await self.wazuh_repo.list_agents()
        sca_policies = await self.wazuh_repo.list_sca_policies()
        alerts = await self.wazuh_repo.list_alerts(limit=200)
        risks = await self.risk_repo.list_risks()
        heatmap = await self.asset_risk_uc.get_risk_heatmap()

        active_agents = sum(1 for a in agents if a.status == "active")
        alerts_by_severity: Dict[str, Dict[str, Any]] = {}
        high_critical_alerts = 0
        for al in alerts:
            code = al.severity.code
            if code in ("HIGH", "CRITICAL"):
                high_critical_alerts += 1
            if code not in alerts_by_severity:
                alerts_by_severity[code] = {
                    "code": code,
                    "label": al.severity.label,
                    "color_hex": al.severity.color_hex,
                    "count": 0,
                }
            alerts_by_severity[code]["count"] += 1

        risks_by_level: Dict[str, Dict[str, Any]] = {}
        high_critical_risks = 0
        for r in risks:
            code = r.residual_level.code
            if code in ("HIGH", "CRITICAL"):
                high_critical_risks += 1
            if code not in risks_by_level:
                risks_by_level[code] = {
                    "code": code,
                    "label": r.residual_level.label,
                    "color_hex": r.residual_level.color_hex,
                    "count": 0,
                }
            risks_by_level[code]["count"] += 1

        avg_sca_score = (
            round(sum(p.score for p in sca_policies) / len(sca_policies), 2) if sca_policies else 0.0
        )

        return {
            "compliance": compliance,
            "wazuh": {
                "total_agents": len(agents),
                "active_agents": active_agents,
                "total_alerts": len(alerts),
                "high_critical_alerts": high_critical_alerts,
                "average_sca_score": avg_sca_score,
                "alerts_by_severity": list(alerts_by_severity.values()),
                "sca_policies": [
                    {
                        "agent_name": p.agent.name,
                        "policy_id": p.policy_id,
                        "name": p.name,
                        "pass_count": p.pass_count,
                        "fail_count": p.fail_count,
                        "total_checks": p.total_checks,
                        "score": p.score,
                    }
                    for p in sca_policies
                ],
            },
            "risks": {
                "total_risks": len(risks),
                "high_critical_risks": high_critical_risks,
                "by_level": list(risks_by_level.values()),
                "heatmap": heatmap,
            },
        }

    async def generate_executive_report(
        self, title: str, include_ai_summary: bool, actor: UserModel
    ) -> Tuple[AuditReportModel, bytes]:
        dash = await self.get_dashboard()
        alerts = await self.wazuh_repo.list_alerts(limit=10)
        top_findings = [f"[{a.severity.label}] {a.rule_description} ({a.agent.name})" for a in alerts[:5]]

        ai_summary: Dict[str, Any] = {}
        if include_ai_summary:
            tpl = await self.catalog_repo.get_prompt_template_by_code("GENERATE_EXECUTIVE_SUMMARY")
            if tpl:
                theme_str = ", ".join(
                    f"{t['theme_code']} {t['theme_name']}: {t['compliance_percentage']}%"
                    for t in dash["compliance"]["by_theme"]
                )
                user_prompt = tpl.user_prompt_template.format(
                    compliance_percentage=dash["compliance"]["overall_percentage"],
                    theme_breakdown=theme_str,
                    evaluated_controls=dash["compliance"]["evaluated_controls"],
                    total_controls=dash["compliance"]["total_controls"],
                    active_agents=dash["wazuh"]["active_agents"],
                    total_agents=dash["wazuh"]["total_agents"],
                    total_alerts=dash["wazuh"]["total_alerts"],
                    high_critical_alerts=dash["wazuh"]["high_critical_alerts"],
                    total_risks=dash["risks"]["total_risks"],
                    high_critical_risks=dash["risks"]["high_critical_risks"],
                    top_findings="; ".join(top_findings) or "Sin alertas criticas recientes",
                )
                output = await self.ai_gateway.analyze_json(tpl.system_prompt, user_prompt)
                ai_summary = output.structured_response

        report_record = await self.report_repo.create_report(
            AuditReportModel(
                title=title,
                compliance_percentage=dash["compliance"]["overall_percentage"],
                total_alerts_snapshot=dash["wazuh"]["total_alerts"],
                total_risks_snapshot=dash["risks"]["total_risks"],
                executive_summary=ai_summary,
                generated_by_id=actor.id,
            )
        )
        await self.user_repo.log_action(actor.id, "GENERATE_AUDIT_REPORT", "audit_report", str(report_record.id))
        await self.report_repo.session.commit()

        pdf_payload = {
            "title": title,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "generated_by": actor.full_name,
            "compliance_percentage": dash["compliance"]["overall_percentage"],
            "evaluated_controls": dash["compliance"]["evaluated_controls"],
            "total_controls": dash["compliance"]["total_controls"],
            "by_theme": dash["compliance"]["by_theme"],
            "active_agents": dash["wazuh"]["active_agents"],
            "total_agents": dash["wazuh"]["total_agents"],
            "total_alerts": dash["wazuh"]["total_alerts"],
            "high_critical_alerts": dash["wazuh"]["high_critical_alerts"],
            "total_risks": dash["risks"]["total_risks"],
            "high_critical_risks": dash["risks"]["high_critical_risks"],
            "sca_policies": dash["wazuh"]["sca_policies"],
            "executive_summary": ai_summary,
        }
        pdf_bytes = self.pdf_renderer.render_audit_report(pdf_payload)
        return report_record, pdf_bytes

    async def list_reports(self) -> List[Dict[str, Any]]:
        rows = await self.report_repo.list_reports()
        return [
            {
                "id": r.id,
                "title": r.title,
                "compliance_percentage": r.compliance_percentage,
                "total_alerts_snapshot": r.total_alerts_snapshot,
                "total_risks_snapshot": r.total_risks_snapshot,
                "executive_summary": r.executive_summary,
                "generated_by": r.generated_by.full_name if r.generated_by else None,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]

