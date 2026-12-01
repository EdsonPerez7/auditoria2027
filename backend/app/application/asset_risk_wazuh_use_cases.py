"""Casos de uso: Gestion de Activos, Matriz de Riesgos ISO 27005 e Integracion Wazuh."""

from typing import Any, Dict, List, Optional

from app.core.config import Settings
from app.core.exceptions import ConflictError, NotFoundError
from app.domain.ports import IWazuhGateway
from app.domain.services import RiskCalculatorService, WazuhIsoMapperService
from app.infrastructure.database.models import RiskModel, UserModel, WazuhAlertModel
from app.infrastructure.repositories.audit_repositories import (
    AssetRepository,
    CatalogRepository,
    IsoControlRepository,
    RiskRepository,
    UserRepository,
    WazuhRepository,
)


class AssetRiskUseCases:
    def __init__(
        self,
        asset_repo: AssetRepository,
        risk_repo: RiskRepository,
        iso_repo: IsoControlRepository,
        catalog_repo: CatalogRepository,
        user_repo: UserRepository,
    ):
        self.asset_repo = asset_repo
        self.risk_repo = risk_repo
        self.iso_repo = iso_repo
        self.catalog_repo = catalog_repo
        self.user_repo = user_repo

    async def list_assets(self) -> List[Dict[str, Any]]:
        assets = await self.asset_repo.list_assets()
        return [self._serialize_asset(a) for a in assets]

    async def create_asset(
        self,
        code: str,
        name: str,
        description: Optional[str],
        asset_type_code: str,
        criticality_code: str,
        hostname_or_ip: Optional[str],
        environment: str,
        iso_control_codes: List[str],
        actor: UserModel,
    ) -> Dict[str, Any]:
        if await self.asset_repo.get_by_code(code):
            raise ConflictError(f"Ya existe un activo con el codigo {code}.")
        asset_type = await self.catalog_repo.get_asset_type_by_code(asset_type_code)
        if not asset_type:
            raise NotFoundError(f"Tipo de activo no encontrado: {asset_type_code}")
        criticality = await self.catalog_repo.get_criticality_by_code(criticality_code)
        if not criticality:
            raise NotFoundError(f"Criticidad no encontrada: {criticality_code}")
        controls = await self.iso_repo.get_by_codes(iso_control_codes)

        asset = await self.asset_repo.create_asset(
            code=code.strip().upper(),
            name=name.strip(),
            description=description,
            asset_type_id=asset_type.id,
            criticality_id=criticality.id,
            owner_id=actor.id,
            hostname_or_ip=hostname_or_ip,
            environment=environment,
            control_ids=[c.id for c in controls],
        )
        await self.user_repo.log_action(actor.id, "CREATE_ASSET", "asset", asset.code)
        await self.asset_repo.session.commit()
        return self._serialize_asset(asset)

    async def delete_asset(self, asset_id: int, actor: UserModel) -> None:
        asset = await self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise NotFoundError(f"Activo {asset_id} no encontrado.")
        await self.asset_repo.delete_asset(asset)
        await self.user_repo.log_action(actor.id, "DELETE_ASSET", "asset", str(asset_id))
        await self.asset_repo.session.commit()

    async def list_risks(self) -> List[Dict[str, Any]]:
        risks = await self.risk_repo.list_risks()
        return [self._serialize_risk(r) for r in risks]

    async def create_risk(
        self,
        code: str,
        title: str,
        threat_description: str,
        vulnerability_description: str,
        asset_id: int,
        inherent_likelihood: int,
        inherent_impact: int,
        residual_likelihood: int,
        residual_impact: int,
        treatment_code: str,
        treatment_plan: Optional[str],
        iso_control_codes: List[str],
        actor: UserModel,
    ) -> Dict[str, Any]:
        if await self.risk_repo.get_by_code(code):
            raise ConflictError(f"Ya existe un riesgo con el codigo {code}.")
        asset = await self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise NotFoundError(f"Activo {asset_id} no encontrado.")
        treatment = await self.catalog_repo.get_treatment_by_code(treatment_code)
        if not treatment:
            raise NotFoundError(f"Tratamiento de riesgo no encontrado: {treatment_code}")

        risk_levels = await self.catalog_repo.get_risk_level_vos()
        inherent = RiskCalculatorService.calculate(inherent_likelihood, inherent_impact, risk_levels)
        residual = RiskCalculatorService.calculate(residual_likelihood, residual_impact, risk_levels)
        controls = await self.iso_repo.get_by_codes(iso_control_codes)

        model = RiskModel(
            code=code.strip().upper(),
            title=title.strip(),
            threat_description=threat_description,
            vulnerability_description=vulnerability_description,
            asset_id=asset.id,
            inherent_likelihood=inherent_likelihood,
            inherent_impact=inherent_impact,
            inherent_score=inherent.score,
            inherent_level_id=inherent.level.id,
            residual_likelihood=residual_likelihood,
            residual_impact=residual_impact,
            residual_score=residual.score,
            residual_level_id=residual.level.id,
            treatment_id=treatment.id,
            treatment_plan=treatment_plan,
            owner_id=actor.id,
        )
        created = await self.risk_repo.create_risk(model, [c.id for c in controls])
        await self.user_repo.log_action(actor.id, "CREATE_RISK", "risk", created.code)
        await self.risk_repo.session.commit()
        return self._serialize_risk(created)

    async def update_risk(
        self,
        risk_id: int,
        payload: Dict[str, Any],
        actor: UserModel,
    ) -> Dict[str, Any]:
        risk = await self.risk_repo.get_by_id(risk_id)
        if not risk:
            raise NotFoundError(f"Riesgo {risk_id} no encontrado.")

        risk_levels = await self.catalog_repo.get_risk_level_vos()
        if "title" in payload and payload["title"] is not None:
            risk.title = payload["title"].strip()
        if "threat_description" in payload and payload["threat_description"] is not None:
            risk.threat_description = payload["threat_description"]
        if "vulnerability_description" in payload and payload["vulnerability_description"] is not None:
            risk.vulnerability_description = payload["vulnerability_description"]
        if "treatment_plan" in payload:
            risk.treatment_plan = payload["treatment_plan"]
        if "treatment_code" in payload and payload["treatment_code"] is not None:
            treatment = await self.catalog_repo.get_treatment_by_code(payload["treatment_code"])
            if not treatment:
                raise NotFoundError(f"Tratamiento invalido: {payload['treatment_code']}")
            risk.treatment_id = treatment.id

        inh_l = payload.get("inherent_likelihood") or risk.inherent_likelihood
        inh_i = payload.get("inherent_impact") or risk.inherent_impact
        res_l = payload.get("residual_likelihood") or risk.residual_likelihood
        res_i = payload.get("residual_impact") or risk.residual_impact

        inherent = RiskCalculatorService.calculate(inh_l, inh_i, risk_levels)
        residual = RiskCalculatorService.calculate(res_l, res_i, risk_levels)

        risk.inherent_likelihood = inh_l
        risk.inherent_impact = inh_i
        risk.inherent_score = inherent.score
        risk.inherent_level_id = inherent.level.id
        risk.residual_likelihood = res_l
        risk.residual_impact = res_i
        risk.residual_score = residual.score
        risk.residual_level_id = residual.level.id

        if "iso_control_codes" in payload and payload["iso_control_codes"] is not None:
            controls = await self.iso_repo.get_by_codes(payload["iso_control_codes"])
            risk = await self.risk_repo.update_risk_controls(risk, [c.id for c in controls])
        else:
            await self.risk_repo.session.commit()
            risk = await self.risk_repo.get_by_id(risk_id)

        await self.user_repo.log_action(actor.id, "UPDATE_RISK", "risk", risk.code)
        await self.risk_repo.session.commit()
        return self._serialize_risk(risk)

    async def delete_risk(self, risk_id: int, actor: UserModel) -> None:
        risk = await self.risk_repo.get_by_id(risk_id)
        if not risk:
            raise NotFoundError(f"Riesgo {risk_id} no encontrado.")
        await self.risk_repo.delete_risk(risk)
        await self.user_repo.log_action(actor.id, "DELETE_RISK", "risk", str(risk_id))
        await self.risk_repo.session.commit()

    async def get_risk_heatmap(self) -> Dict[str, Any]:
        risks = await self.risk_repo.list_risks()
        risk_levels = await self.catalog_repo.get_risk_level_vos()
        cells: List[Dict[str, Any]] = []
        for likelihood in range(1, 6):
            for impact in range(1, 6):
                calc = RiskCalculatorService.calculate(likelihood, impact, risk_levels)
                matched = [
                    {"id": r.id, "code": r.code, "title": r.title, "asset_name": r.asset.name}
                    for r in risks
                    if r.residual_likelihood == likelihood and r.residual_impact == impact
                ]
                cells.append(
                    {
                        "likelihood": likelihood,
                        "impact": impact,
                        "score": calc.score,
                        "level_code": calc.level.code,
                        "level_label": calc.level.label,
                        "color_hex": calc.level.color_hex,
                        "count": len(matched),
                        "risks": matched,
                    }
                )
        return {"matrix_size": 5, "total_risks": len(risks), "cells": cells}

    @staticmethod
    def _serialize_asset(a) -> Dict[str, Any]:
        return {
            "id": a.id,
            "code": a.code,
            "name": a.name,
            "description": a.description,
            "asset_type": {"code": a.asset_type.code, "name": a.asset_type.name},
            "criticality": {
                "code": a.criticality.code,
                "label": a.criticality.label,
                "score": a.criticality.score,
                "color_hex": a.criticality.color_hex,
            },
            "hostname_or_ip": a.hostname_or_ip,
            "environment": a.environment,
            "iso_controls": [lnk.control.code for lnk in a.control_links],
            "created_at": a.created_at.isoformat(),
        }

    @staticmethod
    def _serialize_risk(r) -> Dict[str, Any]:
        return {
            "id": r.id,
            "code": r.code,
            "title": r.title,
            "threat_description": r.threat_description,
            "vulnerability_description": r.vulnerability_description,
            "asset": {
                "id": r.asset.id,
                "code": r.asset.code,
                "name": r.asset.name,
                "criticality": r.asset.criticality.label,
            },
            "inherent": {
                "likelihood": r.inherent_likelihood,
                "impact": r.inherent_impact,
                "score": r.inherent_score,
                "level_code": r.inherent_level.code,
                "level_label": r.inherent_level.label,
                "color_hex": r.inherent_level.color_hex,
            },
            "residual": {
                "likelihood": r.residual_likelihood,
                "impact": r.residual_impact,
                "score": r.residual_score,
                "level_code": r.residual_level.code,
                "level_label": r.residual_level.label,
                "color_hex": r.residual_level.color_hex,
                "sla_days": r.residual_level.sla_days,
            },
            "treatment": {"code": r.treatment.code, "label": r.treatment.label},
            "treatment_plan": r.treatment_plan,
            "iso_controls": [lnk.control.code for lnk in r.control_links],
            "created_at": r.created_at.isoformat(),
        }


class WazuhSyncUseCases:
    def __init__(
        self,
        wazuh_gateway: IWazuhGateway,
        wazuh_repo: WazuhRepository,
        catalog_repo: CatalogRepository,
        user_repo: UserRepository,
        settings: Settings,
    ):
        self.wazuh_gateway = wazuh_gateway
        self.wazuh_repo = wazuh_repo
        self.catalog_repo = catalog_repo
        self.user_repo = user_repo
        self.settings = settings

    async def sync_from_wazuh(self, actor: Optional[UserModel] = None) -> Dict[str, Any]:
        # 1. Sincronizar agentes y sus politicas SCA
        ext_agents = await self.wazuh_gateway.fetch_agents()
        agents_by_wz_id = {}
        sca_synced = 0

        for ag in ext_agents:
            db_agent = await self.wazuh_repo.upsert_agent(
                wazuh_agent_id=ag.wazuh_agent_id,
                name=ag.name,
                ip=ag.ip,
                os_name=ag.os_name,
                os_version=ag.os_version,
                os_arch=ag.os_arch,
                wazuh_version=ag.wazuh_version,
                status=ag.status,
                last_keep_alive=ag.last_keep_alive,
            )
            agents_by_wz_id[ag.wazuh_agent_id] = db_agent

            policies = await self.wazuh_gateway.fetch_sca_policies(ag.wazuh_agent_id)
            for pol in policies:
                await self.wazuh_repo.upsert_sca_policy(
                    agent_id=db_agent.id,
                    policy_id=pol.policy_id,
                    name=pol.name,
                    description=pol.description,
                    total_checks=pol.total_checks,
                    pass_count=pol.pass_count,
                    fail_count=pol.fail_count,
                    invalid_count=pol.invalid_count,
                    score=pol.score,
                    end_scan=pol.end_scan,
                )
                sca_synced += 1

        # 2. Sincronizar alertas recientes desde Wazuh Indexer y mapear dinamicamente a ISO 27001
        ext_alerts = await self.wazuh_gateway.fetch_recent_alerts(
            limit=self.settings.WAZUH_SYNC_ALERT_LIMIT,
            min_level=self.settings.WAZUH_MIN_ALERT_LEVEL,
        )
        severities = await self.catalog_repo.get_alert_severity_vos()
        mapping_rules = await self.catalog_repo.get_wazuh_mapping_rule_vos()

        new_alerts = 0
        total_iso_mappings = 0
        for ext_alert in ext_alerts:
            if await self.wazuh_repo.get_alert_by_external_id(ext_alert.external_id):
                continue

            db_agent = agents_by_wz_id.get(ext_alert.wazuh_agent_id)
            if not db_agent:
                db_agent = await self.wazuh_repo.upsert_agent(
                    wazuh_agent_id=ext_alert.wazuh_agent_id,
                    name=ext_alert.agent_name,
                    ip=ext_alert.agent_ip,
                    status="unknown",
                )
                agents_by_wz_id[ext_alert.wazuh_agent_id] = db_agent

            severity_vo = WazuhIsoMapperService.resolve_severity(ext_alert.rule_level, severities)
            matched = WazuhIsoMapperService.map_alert_to_controls(
                rule_groups=ext_alert.rule_groups,
                rule_level=ext_alert.rule_level,
                mapping_rules=mapping_rules,
            )

            alert_model = WazuhAlertModel(
                external_id=ext_alert.external_id,
                agent_id=db_agent.id,
                severity_id=severity_vo.id,
                rule_id=ext_alert.rule_id,
                rule_level=ext_alert.rule_level,
                rule_description=ext_alert.rule_description,
                full_log=ext_alert.full_log,
                event_timestamp=ext_alert.event_timestamp,
                is_acknowledged=False,
                raw_payload=ext_alert.raw_payload,
            )
            await self.wazuh_repo.create_alert_with_relations(
                alert=alert_model,
                groups=ext_alert.rule_groups,
                mappings=[(m.control_id, m.mapping_rule_id) for m in matched],
            )
            new_alerts += 1
            total_iso_mappings += len(matched)

        if actor:
            await self.user_repo.log_action(
                actor.id,
                "SYNC_WAZUH",
                "wazuh",
                None,
                {"agents": len(ext_agents), "sca_policies": sca_synced, "new_alerts": new_alerts},
            )
        await self.wazuh_repo.session.commit()
        return {
            "agents_synced": len(ext_agents),
            "sca_policies_synced": sca_synced,
            "alerts_fetched": len(ext_alerts),
            "new_alerts_ingested": new_alerts,
            "iso_control_mappings_created": total_iso_mappings,
        }

    async def list_agents(self) -> List[Dict[str, Any]]:
        agents = await self.wazuh_repo.list_agents()
        return [
            {
                "id": ag.id,
                "wazuh_agent_id": ag.wazuh_agent_id,
                "name": ag.name,
                "ip": ag.ip,
                "os_name": ag.os_name,
                "os_version": ag.os_version,
                "os_arch": ag.os_arch,
                "wazuh_version": ag.wazuh_version,
                "status": ag.status,
                "last_keep_alive": ag.last_keep_alive,
                "sca_policies": [
                    {
                        "policy_id": p.policy_id,
                        "name": p.name,
                        "total_checks": p.total_checks,
                        "pass_count": p.pass_count,
                        "fail_count": p.fail_count,
                        "invalid_count": p.invalid_count,
                        "score": p.score,
                        "end_scan": p.end_scan,
                    }
                    for p in ag.sca_policies
                ],
            }
            for ag in agents
        ]

    async def list_alerts(
        self,
        limit: int = 50,
        severity_code: Optional[str] = None,
        control_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        alerts = await self.wazuh_repo.list_alerts(
            limit=limit, severity_code=severity_code, control_code=control_code
        )
        return [self._serialize_alert(a) for a in alerts]

    async def acknowledge_alert(self, alert_id: int, actor: UserModel) -> Dict[str, Any]:
        alert = await self.wazuh_repo.get_alert_by_id(alert_id)
        if not alert:
            raise NotFoundError(f"Alerta Wazuh {alert_id} no encontrada.")
        alert.is_acknowledged = True
        await self.user_repo.log_action(actor.id, "ACK_WAZUH_ALERT", "wazuh_alert", str(alert_id))
        await self.wazuh_repo.session.commit()
        return self._serialize_alert(alert)

    async def health_check(self) -> Dict[str, Any]:
        return await self.wazuh_gateway.health_check()

    @staticmethod
    def _serialize_alert(a: WazuhAlertModel) -> Dict[str, Any]:
        return {
            "id": a.id,
            "external_id": a.external_id,
            "agent": {"wazuh_agent_id": a.agent.wazuh_agent_id, "name": a.agent.name, "ip": a.agent.ip},
            "severity": {
                "code": a.severity.code,
                "label": a.severity.label,
                "color_hex": a.severity.color_hex,
            },
            "rule_id": a.rule_id,
            "rule_level": a.rule_level,
            "rule_description": a.rule_description,
            "rule_groups": [g.group_name for g in a.groups],
            "mapped_iso_controls": [
                {"code": m.control.code, "title": m.control.title} for m in a.control_mappings
            ],
            "full_log": a.full_log,
            "event_timestamp": a.event_timestamp.isoformat(),
            "is_acknowledged": a.is_acknowledged,
        }

