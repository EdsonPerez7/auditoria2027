"""Casos de uso: Autenticacion, Catalogos SSOT y Cumplimiento ISO/IEC 27001:2022."""

from typing import Any, Dict, List, Optional

from app.core.config import Settings
from app.core.exceptions import ConflictError, NotFoundError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.domain.services import ComplianceScoreService
from app.infrastructure.database.models import UserModel
from app.infrastructure.repositories.audit_repositories import (
    CatalogRepository,
    IsoControlRepository,
    UserRepository,
)


class AuthUseCases:
    def __init__(self, user_repo: UserRepository, settings: Settings):
        self.user_repo = user_repo
        self.settings = settings

    async def login(self, email: str, password: str) -> Dict[str, Any]:
        user = await self.user_repo.get_by_email(email.strip().lower())
        if not user or not user.is_active or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Correo o contrasena incorrectos.")
        token = create_access_token(
            subject=str(user.id),
            role_code=user.role.code,
            settings=self.settings,
            extra_claims={"email": user.email},
        )
        await self.user_repo.log_action(user.id, "LOGIN", "user", str(user.id))
        await self.user_repo.session.commit()
        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in_minutes": self.settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
            "user": self._serialize_user(user),
        }

    async def register_user(
        self,
        email: str,
        full_name: str,
        password: str,
        role_code: str,
        actor: UserModel,
    ) -> Dict[str, Any]:
        clean_email = email.strip().lower()
        if await self.user_repo.get_by_email(clean_email):
            raise ConflictError(f"Ya existe un usuario registrado con el correo {clean_email}.")
        role = await self.user_repo.get_role_by_code(role_code)
        if not role:
            raise NotFoundError(f"Rol no encontrado en catalogo: {role_code}")
        created = await self.user_repo.create_user(
            email=clean_email,
            full_name=full_name.strip(),
            password_hash=hash_password(password),
            role_id=role.id,
        )
        await self.user_repo.log_action(
            actor.id, "CREATE_USER", "user", str(created.id), {"role": role.code}
        )
        await self.user_repo.session.commit()
        return self._serialize_user(created)

    @staticmethod
    def _serialize_user(user: UserModel) -> Dict[str, Any]:
        return {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role_code": user.role.code,
            "role_name": user.role.name,
            "is_active": user.is_active,
        }


class CatalogUseCases:
    def __init__(self, catalog_repo: CatalogRepository):
        self.catalog_repo = catalog_repo

    async def get_all(self) -> Dict[str, Any]:
        raw = await self.catalog_repo.get_all_catalogs()
        return {
            "roles": [{"code": r.code, "name": r.name, "description": r.description} for r in raw["roles"]],
            "iso_themes": [
                {
                    "code": t.code,
                    "name": t.name,
                    "control_count": t.control_count,
                    "display_order": t.display_order,
                }
                for t in raw["iso_themes"]
            ],
            "compliance_statuses": [
                {
                    "code": s.code,
                    "label": s.label,
                    "weight": s.weight,
                    "color_hex": s.color_hex,
                    "display_order": s.display_order,
                }
                for s in raw["compliance_statuses"]
            ],
            "asset_types": [
                {"code": a.code, "name": a.name, "description": a.description} for a in raw["asset_types"]
            ],
            "asset_criticalities": [
                {"code": c.code, "label": c.label, "score": c.score, "color_hex": c.color_hex}
                for c in raw["asset_criticalities"]
            ],
            "likelihood_scales": [
                {"score": x.score, "code": x.code, "label": x.label, "description": x.description}
                for x in raw["likelihood_scales"]
            ],
            "impact_scales": [
                {"score": x.score, "code": x.code, "label": x.label, "description": x.description}
                for x in raw["impact_scales"]
            ],
            "risk_levels": [
                {
                    "code": r.code,
                    "label": r.label,
                    "min_score": r.min_score,
                    "max_score": r.max_score,
                    "color_hex": r.color_hex,
                    "sla_days": r.sla_days,
                    "action_guidance": r.action_guidance,
                }
                for r in raw["risk_levels"]
            ],
            "risk_treatments": [
                {"code": t.code, "label": t.label, "description": t.description}
                for t in raw["risk_treatments"]
            ],
            "alert_severities": [
                {
                    "code": s.code,
                    "label": s.label,
                    "min_wazuh_level": s.min_wazuh_level,
                    "max_wazuh_level": s.max_wazuh_level,
                    "color_hex": s.color_hex,
                }
                for s in raw["alert_severities"]
            ],
        }


class IsoComplianceUseCases:
    def __init__(
        self,
        iso_repo: IsoControlRepository,
        catalog_repo: CatalogRepository,
        user_repo: UserRepository,
    ):
        self.iso_repo = iso_repo
        self.catalog_repo = catalog_repo
        self.user_repo = user_repo

    async def list_controls(
        self,
        theme_code: Optional[str] = None,
        status_code: Optional[str] = None,
        search: Optional[str] = None,
        automatable_only: bool = False,
    ) -> List[Dict[str, Any]]:
        controls = await self.iso_repo.list_controls(
            theme_code=theme_code,
            status_code=status_code,
            search=search,
            automatable_only=automatable_only,
        )
        alert_counts = await self.iso_repo.get_alert_counts_by_control()
        return [self._serialize_control(c, alert_counts.get(c.id, 0)) for c in controls]

    async def get_control_detail(self, control_code: str) -> Dict[str, Any]:
        ctrl = await self.iso_repo.get_by_code(control_code)
        if not ctrl:
            raise NotFoundError(f"Control ISO {control_code} no encontrado.")
        alert_counts = await self.iso_repo.get_alert_counts_by_control()
        return self._serialize_control(ctrl, alert_counts.get(ctrl.id, 0), include_evidences=True)

    async def update_assessment(
        self,
        control_code: str,
        status_code: str,
        notes: Optional[str],
        justification_soa: Optional[str],
        actor: UserModel,
    ) -> Dict[str, Any]:
        ctrl = await self.iso_repo.get_by_code(control_code)
        if not ctrl or not ctrl.assessment:
            raise NotFoundError(f"Control ISO {control_code} no encontrado.")
        status = await self.catalog_repo.get_compliance_status_by_code(status_code)
        if not status:
            raise NotFoundError(f"Estado de cumplimiento invalido: {status_code}")

        ctrl.assessment.status_id = status.id
        ctrl.assessment.notes = notes
        ctrl.assessment.justification_soa = justification_soa
        ctrl.assessment.updated_by_id = actor.id
        await self.user_repo.log_action(
            actor.id,
            "UPDATE_CONTROL_ASSESSMENT",
            "iso_control",
            control_code,
            {"status": status_code},
        )
        await self.iso_repo.session.commit()
        refreshed = await self.iso_repo.get_by_code(control_code)
        alert_counts = await self.iso_repo.get_alert_counts_by_control()
        return self._serialize_control(refreshed, alert_counts.get(refreshed.id, 0), include_evidences=True)

    async def add_evidence(
        self,
        control_code: str,
        title: str,
        description: Optional[str],
        reference_url: Optional[str],
        evidence_type: str,
        actor: UserModel,
    ) -> Dict[str, Any]:
        ctrl = await self.iso_repo.get_by_code(control_code)
        if not ctrl or not ctrl.assessment:
            raise NotFoundError(f"Control ISO {control_code} no encontrado.")
        ev = await self.iso_repo.add_evidence(
            assessment_id=ctrl.assessment.id,
            title=title,
            description=description,
            reference_url=reference_url,
            evidence_type=evidence_type,
            uploaded_by_id=actor.id,
        )
        await self.user_repo.log_action(
            actor.id, "ADD_CONTROL_EVIDENCE", "iso_control", control_code, {"evidence_id": ev.id}
        )
        await self.iso_repo.session.commit()
        return {
            "id": ev.id,
            "title": ev.title,
            "description": ev.description,
            "reference_url": ev.reference_url,
            "evidence_type": ev.evidence_type,
            "created_at": ev.created_at.isoformat(),
        }

    async def get_compliance_summary(self) -> Dict[str, Any]:
        themes, records = await self.iso_repo.get_compliance_inputs()
        summary = ComplianceScoreService.compute_summary(themes, records)
        return {
            "total_controls": summary.total_controls,
            "applicable_controls": summary.applicable_controls,
            "evaluated_controls": summary.evaluated_controls,
            "overall_percentage": summary.overall_percentage,
            "by_theme": [
                {
                    "theme_code": t.theme_code,
                    "theme_name": t.theme_name,
                    "total_controls": t.total_controls,
                    "applicable_controls": t.applicable_controls,
                    "evaluated_controls": t.evaluated_controls,
                    "compliant_controls": t.compliant_controls,
                    "compliance_percentage": t.compliance_percentage,
                }
                for t in summary.by_theme
            ],
        }

    @staticmethod
    def _serialize_control(ctrl, alert_count: int, include_evidences: bool = False) -> Dict[str, Any]:
        assessment = ctrl.assessment
        st = assessment.status if assessment else None
        data: Dict[str, Any] = {
            "id": ctrl.id,
            "code": ctrl.code,
            "title": ctrl.title,
            "description": ctrl.description,
            "control_type": ctrl.control_type,
            "automatable_with_wazuh": ctrl.automatable_with_wazuh,
            "theme": {"code": ctrl.theme.code, "name": ctrl.theme.name},
            "status": (
                {"code": st.code, "label": st.label, "color_hex": st.color_hex, "weight": st.weight}
                if st
                else None
            ),
            "notes": assessment.notes if assessment else None,
            "justification_soa": assessment.justification_soa if assessment else None,
            "evidence_count": len(assessment.evidences) if assessment else 0,
            "linked_wazuh_alerts_count": alert_count,
        }
        if include_evidences and assessment:
            data["evidences"] = [
                {
                    "id": e.id,
                    "title": e.title,
                    "description": e.description,
                    "reference_url": e.reference_url,
                    "evidence_type": e.evidence_type,
                    "created_at": e.created_at.isoformat(),
                }
                for e in assessment.evidences
            ]
        return data

