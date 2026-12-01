"""Seeder idempotente que sincroniza los Archivos de la Verdad (SSOT) hacia PostgreSQL 3FN."""

import asyncio
import json
import logging
from pathlib import Path
from typing import Any, Dict

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import hash_password
from app.infrastructure.database.models import (
    AiPromptTemplateModel,
    AlertSeverityModel,
    AssetCriticalityModel,
    AssetTypeModel,
    ComplianceStatusModel,
    ControlAssessmentModel,
    ImpactScaleModel,
    IsoControlModel,
    IsoThemeModel,
    LikelihoodScaleModel,
    RiskLevelModel,
    RiskTreatmentModel,
    RoleModel,
    UserModel,
    WazuhMappingRuleControlModel,
    WazuhMappingRuleModel,
)
from app.infrastructure.database.session import get_session_factory

logger = logging.getLogger(__name__)


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_yaml(path: Path) -> Dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


async def _upsert_by_code(session: AsyncSession, model_cls, code: str, values: Dict[str, Any]):
    stmt = select(model_cls).where(model_cls.code == code)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        for k, v in values.items():
            setattr(existing, k, v)
        return existing
    obj = model_cls(code=code, **values)
    session.add(obj)
    await session.flush()
    return obj


async def seed_all_from_ssot(session: AsyncSession) -> Dict[str, int]:
    settings = get_settings()
    ssot_dir = settings.ssot_path

    system_catalogs = _read_json(ssot_dir / "system_catalogs.json")
    risk_methodology = _read_json(ssot_dir / "risk_methodology.json")
    iso_catalog = _read_json(ssot_dir / "iso27001_2022_catalog.json")
    wazuh_mapping = _read_json(ssot_dir / "wazuh_iso_mapping.json")
    ai_prompts = _read_yaml(ssot_dir / "ai_prompts.yaml")

    # 1. Roles
    roles_by_code: Dict[str, RoleModel] = {}
    for r in system_catalogs["roles"]:
        roles_by_code[r["code"]] = await _upsert_by_code(
            session, RoleModel, r["code"], {"name": r["name"], "description": r["description"]}
        )

    # 2. Estados de cumplimiento
    statuses_by_code: Dict[str, ComplianceStatusModel] = {}
    for st in system_catalogs["compliance_statuses"]:
        statuses_by_code[st["code"]] = await _upsert_by_code(
            session,
            ComplianceStatusModel,
            st["code"],
            {
                "label": st["label"],
                "weight": st["weight"],
                "color_hex": st["color_hex"],
                "display_order": st["display_order"],
            },
        )

    # 3. Tipos y criticidades de activos
    for at in system_catalogs["asset_types"]:
        await _upsert_by_code(
            session, AssetTypeModel, at["code"], {"name": at["name"], "description": at["description"]}
        )
    for ac in system_catalogs["asset_criticalities"]:
        await _upsert_by_code(
            session,
            AssetCriticalityModel,
            ac["code"],
            {"label": ac["label"], "score": ac["score"], "color_hex": ac["color_hex"]},
        )

    # 4. Severidades de alertas Wazuh
    for sev in system_catalogs["alert_severities"]:
        await _upsert_by_code(
            session,
            AlertSeverityModel,
            sev["code"],
            {
                "label": sev["label"],
                "min_wazuh_level": sev["min_wazuh_level"],
                "max_wazuh_level": sev["max_wazuh_level"],
                "color_hex": sev["color_hex"],
            },
        )

    # 5. Metodologia de Riesgos ISO 27005
    for ls in risk_methodology["likelihood_scale"]:
        await _upsert_by_code(
            session,
            LikelihoodScaleModel,
            ls["code"],
            {"score": ls["score"], "label": ls["label"], "description": ls["description"]},
        )
    for im in risk_methodology["impact_scale"]:
        await _upsert_by_code(
            session,
            ImpactScaleModel,
            im["code"],
            {"score": im["score"], "label": im["label"], "description": im["description"]},
        )
    for rl in risk_methodology["risk_levels"]:
        await _upsert_by_code(
            session,
            RiskLevelModel,
            rl["code"],
            {
                "label": rl["label"],
                "min_score": rl["min_score"],
                "max_score": rl["max_score"],
                "color_hex": rl["color_hex"],
                "sla_days": rl["sla_days"],
                "action_guidance": rl["action_guidance"],
            },
        )
    for rt in risk_methodology["risk_treatments"]:
        await _upsert_by_code(
            session,
            RiskTreatmentModel,
            rt["code"],
            {"label": rt["label"], "description": rt["description"]},
        )

    # 6. Temas y 93 Controles ISO/IEC 27001:2022
    themes_by_code: Dict[str, IsoThemeModel] = {}
    for th in iso_catalog["themes"]:
        themes_by_code[th["code"]] = await _upsert_by_code(
            session,
            IsoThemeModel,
            th["code"],
            {
                "name": th["name"],
                "control_count": th["control_count"],
                "display_order": th["display_order"],
            },
        )

    default_status = statuses_by_code["NOT_EVALUATED"]
    controls_by_code: Dict[str, IsoControlModel] = {}
    for ctrl in iso_catalog["controls"]:
        theme = themes_by_code[ctrl["theme_code"]]
        control_obj = await _upsert_by_code(
            session,
            IsoControlModel,
            ctrl["code"],
            {
                "theme_id": theme.id,
                "title": ctrl["title"],
                "description": ctrl["description"],
                "control_type": ctrl["control_type"],
                "automatable_with_wazuh": ctrl["automatable_with_wazuh"],
            },
        )
        controls_by_code[ctrl["code"]] = control_obj

        # Inicializar assessment 1:1 si no existe
        existing_assessment = (
            await session.execute(
                select(ControlAssessmentModel).where(ControlAssessmentModel.control_id == control_obj.id)
            )
        ).scalar_one_or_none()
        if not existing_assessment:
            session.add(
                ControlAssessmentModel(
                    control_id=control_obj.id,
                    status_id=default_status.id,
                )
            )

    await session.flush()

    # 7. Reglas declarativas de mapeo Wazuh -> ISO 27001 (3FN con tabla puente)
    for rule in wazuh_mapping["mapping_rules"]:
        rule_obj = await _upsert_by_code(
            session,
            WazuhMappingRuleModel,
            rule["code"],
            {
                "name": rule["name"],
                "wazuh_group": rule["wazuh_group"],
                "min_rule_level": rule["min_rule_level"],
                "compliance_impact": rule["compliance_impact"],
                "description": rule["description"],
                "is_active": True,
            },
        )
        for iso_code in rule["iso_control_codes"]:
            control_obj = controls_by_code[iso_code]
            existing_link = (
                await session.execute(
                    select(WazuhMappingRuleControlModel).where(
                        WazuhMappingRuleControlModel.mapping_rule_id == rule_obj.id,
                        WazuhMappingRuleControlModel.control_id == control_obj.id,
                    )
                )
            ).scalar_one_or_none()
            if not existing_link:
                session.add(
                    WazuhMappingRuleControlModel(
                        mapping_rule_id=rule_obj.id,
                        control_id=control_obj.id,
                    )
                )

    # 8. Plantillas de prompts IA (Groq)
    for tpl in ai_prompts["templates"]:
        await _upsert_by_code(
            session,
            AiPromptTemplateModel,
            tpl["code"],
            {
                "name": tpl["name"],
                "version": tpl["version"],
                "response_format": tpl["response_format"],
                "system_prompt": tpl["system_prompt"],
                "user_prompt_template": tpl["user_prompt_template"],
            },
        )

    # 9. Usuario administrador inicial desde .env (nunca hardcodeado)
    admin_user = (
        await session.execute(
            select(UserModel).where(UserModel.email == settings.DEFAULT_ADMIN_EMAIL)
        )
    ).scalar_one_or_none()
    if not admin_user:
        session.add(
            UserModel(
                email=settings.DEFAULT_ADMIN_EMAIL,
                full_name=settings.DEFAULT_ADMIN_FULL_NAME,
                password_hash=hash_password(settings.DEFAULT_ADMIN_PASSWORD),
                role_id=roles_by_code["ADMIN"].id,
                is_active=True,
            )
        )

    await session.commit()
    summary = {
        "themes": len(iso_catalog["themes"]),
        "iso_controls": len(iso_catalog["controls"]),
        "wazuh_mapping_rules": len(wazuh_mapping["mapping_rules"]),
        "ai_prompt_templates": len(ai_prompts["templates"]),
        "risk_levels": len(risk_methodology["risk_levels"]),
    }
    logger.info("SSOT Seeder completed successfully: %s", summary)
    return summary


async def _cli_main():
    logging.basicConfig(level=logging.INFO)
    session_factory = get_session_factory()
    async with session_factory() as session:
        result = await seed_all_from_ssot(session)
        print(f"SSOT_SEED_OK: {json.dumps(result)}")


if __name__ == "__main__":
    asyncio.run(_cli_main())

