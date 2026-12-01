"""Repositorios SQLAlchemy asincronos modulares sobre el esquema 3FN."""

from typing import Dict, List, Optional, Sequence, Tuple

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.entities import (
    AlertSeverityVO,
    ComplianceStatusVO,
    RiskLevelVO,
    WazuhMappingRuleVO,
)
from app.infrastructure.database.models import (
    AiAnalysisModel,
    AiPromptTemplateModel,
    AlertControlMappingModel,
    AlertSeverityModel,
    AssetControlLinkModel,
    AssetCriticalityModel,
    AssetModel,
    AssetTypeModel,
    AuditReportModel,
    ComplianceStatusModel,
    ControlAssessmentModel,
    ControlEvidenceModel,
    ImpactScaleModel,
    IsoControlModel,
    IsoThemeModel,
    LikelihoodScaleModel,
    RiskControlLinkModel,
    RiskLevelModel,
    RiskModel,
    RiskTreatmentModel,
    RoleModel,
    SystemAuditLogModel,
    UserModel,
    WazuhAgentModel,
    WazuhAlertGroupModel,
    WazuhAlertModel,
    WazuhMappingRuleControlModel,
    WazuhMappingRuleModel,
    WazuhScaPolicyModel,
)


class CatalogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_catalogs(self) -> Dict[str, list]:
        roles = (await self.session.execute(select(RoleModel).order_by(RoleModel.id))).scalars().all()
        themes = (await self.session.execute(select(IsoThemeModel).order_by(IsoThemeModel.display_order))).scalars().all()
        statuses = (await self.session.execute(select(ComplianceStatusModel).order_by(ComplianceStatusModel.display_order))).scalars().all()
        asset_types = (await self.session.execute(select(AssetTypeModel).order_by(AssetTypeModel.id))).scalars().all()
        criticalities = (await self.session.execute(select(AssetCriticalityModel).order_by(AssetCriticalityModel.score))).scalars().all()
        likelihoods = (await self.session.execute(select(LikelihoodScaleModel).order_by(LikelihoodScaleModel.score))).scalars().all()
        impacts = (await self.session.execute(select(ImpactScaleModel).order_by(ImpactScaleModel.score))).scalars().all()
        risk_levels = (await self.session.execute(select(RiskLevelModel).order_by(RiskLevelModel.min_score))).scalars().all()
        treatments = (await self.session.execute(select(RiskTreatmentModel).order_by(RiskTreatmentModel.id))).scalars().all()
        severities = (await self.session.execute(select(AlertSeverityModel).order_by(AlertSeverityModel.min_wazuh_level))).scalars().all()
        return {
            "roles": roles,
            "iso_themes": themes,
            "compliance_statuses": statuses,
            "asset_types": asset_types,
            "asset_criticalities": criticalities,
            "likelihood_scales": likelihoods,
            "impact_scales": impacts,
            "risk_levels": risk_levels,
            "risk_treatments": treatments,
            "alert_severities": severities,
        }

    async def get_risk_level_vos(self) -> List[RiskLevelVO]:
        rows = (await self.session.execute(select(RiskLevelModel).order_by(RiskLevelModel.min_score))).scalars().all()
        return [
            RiskLevelVO(
                id=r.id,
                code=r.code,
                label=r.label,
                min_score=r.min_score,
                max_score=r.max_score,
                color_hex=r.color_hex,
                sla_days=r.sla_days,
            )
            for r in rows
        ]

    async def get_alert_severity_vos(self) -> List[AlertSeverityVO]:
        rows = (await self.session.execute(select(AlertSeverityModel).order_by(AlertSeverityModel.min_wazuh_level))).scalars().all()
        return [
            AlertSeverityVO(
                id=r.id,
                code=r.code,
                label=r.label,
                min_wazuh_level=r.min_wazuh_level,
                max_wazuh_level=r.max_wazuh_level,
                color_hex=r.color_hex,
            )
            for r in rows
        ]

    async def get_wazuh_mapping_rule_vos(self) -> List[WazuhMappingRuleVO]:
        stmt = (
            select(WazuhMappingRuleModel)
            .where(WazuhMappingRuleModel.is_active.is_(True))
            .options(
                selectinload(WazuhMappingRuleModel.control_links).selectinload(
                    WazuhMappingRuleControlModel.control
                )
            )
        )
        rows = (await self.session.execute(stmt)).scalars().all()
        return [
            WazuhMappingRuleVO(
                id=r.id,
                code=r.code,
                name=r.name,
                wazuh_group=r.wazuh_group,
                min_rule_level=r.min_rule_level,
                compliance_impact=r.compliance_impact,
                iso_control_ids=[lnk.control.id for lnk in r.control_links],
                iso_control_codes=[lnk.control.code for lnk in r.control_links],
            )
            for r in rows
        ]

    async def get_compliance_status_by_code(self, code: str) -> Optional[ComplianceStatusModel]:
        return (await self.session.execute(select(ComplianceStatusModel).where(ComplianceStatusModel.code == code))).scalar_one_or_none()

    async def get_asset_type_by_code(self, code: str) -> Optional[AssetTypeModel]:
        return (await self.session.execute(select(AssetTypeModel).where(AssetTypeModel.code == code))).scalar_one_or_none()

    async def get_criticality_by_code(self, code: str) -> Optional[AssetCriticalityModel]:
        return (await self.session.execute(select(AssetCriticalityModel).where(AssetCriticalityModel.code == code))).scalar_one_or_none()

    async def get_treatment_by_code(self, code: str) -> Optional[RiskTreatmentModel]:
        return (await self.session.execute(select(RiskTreatmentModel).where(RiskTreatmentModel.code == code))).scalar_one_or_none()

    async def get_prompt_template_by_code(self, code: str) -> Optional[AiPromptTemplateModel]:
        return (await self.session.execute(select(AiPromptTemplateModel).where(AiPromptTemplateModel.code == code))).scalar_one_or_none()


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_email(self, email: str) -> Optional[UserModel]:
        stmt = select(UserModel).where(UserModel.email == email).options(selectinload(UserModel.role))
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_by_id(self, user_id: int) -> Optional[UserModel]:
        stmt = select(UserModel).where(UserModel.id == user_id).options(selectinload(UserModel.role))
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_role_by_code(self, code: str) -> Optional[RoleModel]:
        return (await self.session.execute(select(RoleModel).where(RoleModel.code == code))).scalar_one_or_none()

    async def create_user(self, email: str, full_name: str, password_hash: str, role_id: int) -> UserModel:
        user = UserModel(email=email, full_name=full_name, password_hash=password_hash, role_id=role_id, is_active=True)
        self.session.add(user)
        await self.session.commit()
        return await self.get_by_id(user.id)

    async def log_action(
        self,
        user_id: Optional[int],
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        details: Optional[dict] = None,
    ) -> None:
        self.session.add(
            SystemAuditLogModel(
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                details=details,
            )
        )


class IsoControlRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_controls(
        self,
        theme_code: Optional[str] = None,
        status_code: Optional[str] = None,
        search: Optional[str] = None,
        automatable_only: bool = False,
    ) -> List[IsoControlModel]:
        stmt = (
            select(IsoControlModel)
            .join(IsoControlModel.theme)
            .options(
                selectinload(IsoControlModel.theme),
                selectinload(IsoControlModel.assessment).selectinload(ControlAssessmentModel.status),
                selectinload(IsoControlModel.assessment).selectinload(ControlAssessmentModel.evidences),
            )
            .order_by(IsoThemeModel.display_order, IsoControlModel.id)
        )
        if theme_code:
            stmt = stmt.where(IsoThemeModel.code == theme_code)
        if automatable_only:
            stmt = stmt.where(IsoControlModel.automatable_with_wazuh.is_(True))
        if status_code:
            stmt = stmt.join(IsoControlModel.assessment).join(ControlAssessmentModel.status).where(
                ComplianceStatusModel.code == status_code
            )
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                (IsoControlModel.code.ilike(like))
                | (IsoControlModel.title.ilike(like))
                | (IsoControlModel.description.ilike(like))
            )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_by_code(self, code: str) -> Optional[IsoControlModel]:
        stmt = (
            select(IsoControlModel)
            .where(IsoControlModel.code == code)
            .options(
                selectinload(IsoControlModel.theme),
                selectinload(IsoControlModel.assessment).selectinload(ControlAssessmentModel.status),
                selectinload(IsoControlModel.assessment).selectinload(ControlAssessmentModel.evidences),
            )
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_by_codes(self, codes: Sequence[str]) -> List[IsoControlModel]:
        if not codes:
            return []
        stmt = select(IsoControlModel).where(IsoControlModel.code.in_(codes))
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_alert_counts_by_control(self) -> Dict[int, int]:
        stmt = select(
            AlertControlMappingModel.control_id, func.count(AlertControlMappingModel.id)
        ).group_by(AlertControlMappingModel.control_id)
        rows = (await self.session.execute(stmt)).all()
        return {int(cid): int(cnt) for cid, cnt in rows}

    async def get_compliance_inputs(self) -> Tuple[List[Tuple[str, str]], List[Tuple[str, ComplianceStatusVO]]]:
        themes = (await self.session.execute(select(IsoThemeModel).order_by(IsoThemeModel.display_order))).scalars().all()
        controls = await self.list_controls()
        theme_tuples = [(t.code, t.name) for t in themes]
        records: List[Tuple[str, ComplianceStatusVO]] = []
        for ctrl in controls:
            if ctrl.assessment and ctrl.assessment.status:
                st = ctrl.assessment.status
                records.append(
                    (
                        ctrl.theme.code,
                        ComplianceStatusVO(
                            id=st.id,
                            code=st.code,
                            label=st.label,
                            weight=st.weight,
                            color_hex=st.color_hex,
                        ),
                    )
                )
        return theme_tuples, records

    async def add_evidence(
        self,
        assessment_id: int,
        title: str,
        description: Optional[str],
        reference_url: Optional[str],
        evidence_type: str,
        uploaded_by_id: Optional[int],
    ) -> ControlEvidenceModel:
        ev = ControlEvidenceModel(
            assessment_id=assessment_id,
            title=title,
            description=description,
            reference_url=reference_url,
            evidence_type=evidence_type,
            uploaded_by_id=uploaded_by_id,
        )
        self.session.add(ev)
        await self.session.commit()
        await self.session.refresh(ev)
        return ev


class AssetRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_assets(self) -> List[AssetModel]:
        stmt = (
            select(AssetModel)
            .options(
                selectinload(AssetModel.asset_type),
                selectinload(AssetModel.criticality),
                selectinload(AssetModel.control_links).selectinload(AssetControlLinkModel.control),
            )
            .order_by(desc(AssetModel.created_at))
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_by_id(self, asset_id: int) -> Optional[AssetModel]:
        stmt = (
            select(AssetModel)
            .where(AssetModel.id == asset_id)
            .options(
                selectinload(AssetModel.asset_type),
                selectinload(AssetModel.criticality),
                selectinload(AssetModel.control_links).selectinload(AssetControlLinkModel.control),
            )
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_by_code(self, code: str) -> Optional[AssetModel]:
        return (await self.session.execute(select(AssetModel).where(AssetModel.code == code))).scalar_one_or_none()

    async def create_asset(
        self,
        code: str,
        name: str,
        description: Optional[str],
        asset_type_id: int,
        criticality_id: int,
        owner_id: Optional[int],
        hostname_or_ip: Optional[str],
        environment: str,
        control_ids: Sequence[int],
    ) -> AssetModel:
        asset = AssetModel(
            code=code,
            name=name,
            description=description,
            asset_type_id=asset_type_id,
            criticality_id=criticality_id,
            owner_id=owner_id,
            hostname_or_ip=hostname_or_ip,
            environment=environment,
        )
        self.session.add(asset)
        await self.session.flush()
        for cid in control_ids:
            self.session.add(AssetControlLinkModel(asset_id=asset.id, control_id=cid))
        await self.session.commit()
        return await self.get_by_id(asset.id)

    async def delete_asset(self, asset: AssetModel) -> None:
        await self.session.delete(asset)
        await self.session.commit()


class RiskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_risks(self) -> List[RiskModel]:
        stmt = (
            select(RiskModel)
            .options(
                selectinload(RiskModel.asset).selectinload(AssetModel.asset_type),
                selectinload(RiskModel.asset).selectinload(AssetModel.criticality),
                selectinload(RiskModel.inherent_level),
                selectinload(RiskModel.residual_level),
                selectinload(RiskModel.treatment),
                selectinload(RiskModel.control_links).selectinload(RiskControlLinkModel.control),
            )
            .order_by(desc(RiskModel.residual_score), desc(RiskModel.created_at))
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_by_id(self, risk_id: int) -> Optional[RiskModel]:
        stmt = (
            select(RiskModel)
            .where(RiskModel.id == risk_id)
            .options(
                selectinload(RiskModel.asset).selectinload(AssetModel.asset_type),
                selectinload(RiskModel.asset).selectinload(AssetModel.criticality),
                selectinload(RiskModel.inherent_level),
                selectinload(RiskModel.residual_level),
                selectinload(RiskModel.treatment),
                selectinload(RiskModel.control_links).selectinload(RiskControlLinkModel.control),
            )
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_by_code(self, code: str) -> Optional[RiskModel]:
        return (await self.session.execute(select(RiskModel).where(RiskModel.code == code))).scalar_one_or_none()

    async def create_risk(self, risk: RiskModel, control_ids: Sequence[int]) -> RiskModel:
        self.session.add(risk)
        await self.session.flush()
        for cid in control_ids:
            self.session.add(RiskControlLinkModel(risk_id=risk.id, control_id=cid))
        await self.session.commit()
        return await self.get_by_id(risk.id)

    async def update_risk_controls(self, risk: RiskModel, control_ids: Sequence[int]) -> RiskModel:
        risk.control_links.clear()
        await self.session.flush()
        for cid in control_ids:
            self.session.add(RiskControlLinkModel(risk_id=risk.id, control_id=cid))
        await self.session.commit()
        return await self.get_by_id(risk.id)

    async def delete_risk(self, risk: RiskModel) -> None:
        await self.session.delete(risk)
        await self.session.commit()


class WazuhRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert_agent(self, **kwargs) -> WazuhAgentModel:
        existing = (
            await self.session.execute(
                select(WazuhAgentModel).where(WazuhAgentModel.wazuh_agent_id == kwargs["wazuh_agent_id"])
            )
        ).scalar_one_or_none()
        if existing:
            for k, v in kwargs.items():
                setattr(existing, k, v)
            return existing
        agent = WazuhAgentModel(**kwargs)
        self.session.add(agent)
        await self.session.flush()
        return agent

    async def upsert_sca_policy(self, agent_id: int, policy_id: str, **kwargs) -> WazuhScaPolicyModel:
        existing = (
            await self.session.execute(
                select(WazuhScaPolicyModel).where(
                    WazuhScaPolicyModel.agent_id == agent_id,
                    WazuhScaPolicyModel.policy_id == policy_id,
                )
            )
        ).scalar_one_or_none()
        if existing:
            for k, v in kwargs.items():
                setattr(existing, k, v)
            return existing
        policy = WazuhScaPolicyModel(agent_id=agent_id, policy_id=policy_id, **kwargs)
        self.session.add(policy)
        await self.session.flush()
        return policy

    async def get_alert_by_external_id(self, external_id: str) -> Optional[WazuhAlertModel]:
        return (
            await self.session.execute(
                select(WazuhAlertModel).where(WazuhAlertModel.external_id == external_id)
            )
        ).scalar_one_or_none()

    async def create_alert_with_relations(
        self,
        alert: WazuhAlertModel,
        groups: Sequence[str],
        mappings: Sequence[Tuple[int, int]],
    ) -> WazuhAlertModel:
        self.session.add(alert)
        await self.session.flush()
        for g in sorted({g.strip() for g in groups if g and g.strip()}):
            self.session.add(WazuhAlertGroupModel(alert_id=alert.id, group_name=g))
        for control_id, rule_id in mappings:
            self.session.add(
                AlertControlMappingModel(
                    alert_id=alert.id,
                    control_id=control_id,
                    mapping_rule_id=rule_id,
                )
            )
        return alert

    async def list_agents(self) -> List[WazuhAgentModel]:
        stmt = (
            select(WazuhAgentModel)
            .options(selectinload(WazuhAgentModel.sca_policies))
            .order_by(WazuhAgentModel.wazuh_agent_id)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def list_sca_policies(self) -> List[WazuhScaPolicyModel]:
        stmt = (
            select(WazuhScaPolicyModel)
            .options(selectinload(WazuhScaPolicyModel.agent))
            .order_by(WazuhScaPolicyModel.score)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def list_alerts(
        self,
        limit: int = 50,
        severity_code: Optional[str] = None,
        control_code: Optional[str] = None,
    ) -> List[WazuhAlertModel]:
        stmt = (
            select(WazuhAlertModel)
            .options(
                selectinload(WazuhAlertModel.agent),
                selectinload(WazuhAlertModel.severity),
                selectinload(WazuhAlertModel.groups),
                selectinload(WazuhAlertModel.control_mappings).selectinload(AlertControlMappingModel.control),
            )
            .order_by(desc(WazuhAlertModel.event_timestamp))
            .limit(limit)
        )
        if severity_code:
            stmt = stmt.join(WazuhAlertModel.severity).where(AlertSeverityModel.code == severity_code)
        if control_code:
            stmt = (
                stmt.join(WazuhAlertModel.control_mappings)
                .join(AlertControlMappingModel.control)
                .where(IsoControlModel.code == control_code)
            )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_alert_by_id(self, alert_id: int) -> Optional[WazuhAlertModel]:
        stmt = (
            select(WazuhAlertModel)
            .where(WazuhAlertModel.id == alert_id)
            .options(
                selectinload(WazuhAlertModel.agent),
                selectinload(WazuhAlertModel.severity),
                selectinload(WazuhAlertModel.groups),
                selectinload(WazuhAlertModel.control_mappings).selectinload(AlertControlMappingModel.control),
            )
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()


class AiRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_analysis(self, analysis: AiAnalysisModel) -> AiAnalysisModel:
        self.session.add(analysis)
        await self.session.commit()
        await self.session.refresh(analysis)
        return analysis

    async def list_analyses(
        self,
        alert_id: Optional[int] = None,
        control_id: Optional[int] = None,
        limit: int = 20,
    ) -> List[AiAnalysisModel]:
        stmt = (
            select(AiAnalysisModel)
            .options(selectinload(AiAnalysisModel.prompt_template))
            .order_by(desc(AiAnalysisModel.created_at))
            .limit(limit)
        )
        if alert_id is not None:
            stmt = stmt.where(AiAnalysisModel.alert_id == alert_id)
        if control_id is not None:
            stmt = stmt.where(AiAnalysisModel.control_id == control_id)
        return list((await self.session.execute(stmt)).scalars().all())


class ReportRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_report(self, report: AuditReportModel) -> AuditReportModel:
        self.session.add(report)
        await self.session.commit()
        await self.session.refresh(report)
        return report

    async def list_reports(self, limit: int = 20) -> List[AuditReportModel]:
        stmt = (
            select(AuditReportModel)
            .options(selectinload(AuditReportModel.generated_by))
            .order_by(desc(AuditReportModel.created_at))
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

