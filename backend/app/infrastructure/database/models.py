"""Esquema relacional estrictamente normalizado en 3FN / BCNF para PostgreSQL."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.session import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


# =============================================================================
# 1. CATALOGOS MAESTROS Y RBAC (3FN)
# =============================================================================


class RoleModel(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    users: Mapped[List["UserModel"]] = relationship(back_populates="role")


class UserModel(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    role: Mapped["RoleModel"] = relationship(back_populates="users")


# =============================================================================
# 2. NORMATIVA ISO/IEC 27001:2022 (ANEXO A - 93 CONTROLES)
# =============================================================================


class IsoThemeModel(Base):
    __tablename__ = "iso_themes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    control_count: Mapped[int] = mapped_column(Integer, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)

    controls: Mapped[List["IsoControlModel"]] = relationship(back_populates="theme")


class IsoControlModel(Base):
    __tablename__ = "iso_controls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    theme_id: Mapped[int] = mapped_column(ForeignKey("iso_themes.id", ondelete="RESTRICT"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    control_type: Mapped[str] = mapped_column(String(32), nullable=False)
    automatable_with_wazuh: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    theme: Mapped["IsoThemeModel"] = relationship(back_populates="controls")
    assessment: Mapped[Optional["ControlAssessmentModel"]] = relationship(
        back_populates="control", uselist=False
    )


class ComplianceStatusModel(Base):
    __tablename__ = "compliance_statuses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    weight: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    color_hex: Mapped[str] = mapped_column(String(16), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)


class ControlAssessmentModel(TimestampMixin, Base):
    __tablename__ = "control_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    control_id: Mapped[int] = mapped_column(
        ForeignKey("iso_controls.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    status_id: Mapped[int] = mapped_column(
        ForeignKey("compliance_statuses.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    justification_soa: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    control: Mapped["IsoControlModel"] = relationship(back_populates="assessment")
    status: Mapped["ComplianceStatusModel"] = relationship()
    updated_by: Mapped[Optional["UserModel"]] = relationship()
    evidences: Mapped[List["ControlEvidenceModel"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class ControlEvidenceModel(TimestampMixin, Base):
    __tablename__ = "control_evidences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("control_assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reference_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    evidence_type: Mapped[str] = mapped_column(String(48), nullable=False)
    uploaded_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    assessment: Mapped["ControlAssessmentModel"] = relationship(back_populates="evidences")
    uploaded_by: Mapped[Optional["UserModel"]] = relationship()


# =============================================================================
# 3. GESTION DE ACTIVOS Y RIESGOS (ISO/IEC 27005)
# =============================================================================


class AssetTypeModel(Base):
    __tablename__ = "asset_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class AssetCriticalityModel(Base):
    __tablename__ = "asset_criticalities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(64), nullable=False)
    score: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    color_hex: Mapped[str] = mapped_column(String(16), nullable=False)


class AssetModel(TimestampMixin, Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    asset_type_id: Mapped[int] = mapped_column(
        ForeignKey("asset_types.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    criticality_id: Mapped[int] = mapped_column(
        ForeignKey("asset_criticalities.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    owner_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    hostname_or_ip: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    environment: Mapped[str] = mapped_column(String(48), nullable=False)

    asset_type: Mapped["AssetTypeModel"] = relationship()
    criticality: Mapped["AssetCriticalityModel"] = relationship()
    owner: Mapped[Optional["UserModel"]] = relationship()
    control_links: Mapped[List["AssetControlLinkModel"]] = relationship(
        back_populates="asset", cascade="all, delete-orphan"
    )
    risks: Mapped[List["RiskModel"]] = relationship(back_populates="asset", cascade="all, delete-orphan")


class AssetControlLinkModel(Base):
    __tablename__ = "asset_controls"
    __table_args__ = (UniqueConstraint("asset_id", "control_id", name="uq_asset_control"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id", ondelete="CASCADE"), nullable=False, index=True)
    control_id: Mapped[int] = mapped_column(ForeignKey("iso_controls.id", ondelete="CASCADE"), nullable=False, index=True)

    asset: Mapped["AssetModel"] = relationship(back_populates="control_links")
    control: Mapped["IsoControlModel"] = relationship()


class LikelihoodScaleModel(Base):
    __tablename__ = "likelihood_scales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    score: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class ImpactScaleModel(Base):
    __tablename__ = "impact_scales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    score: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class RiskLevelModel(Base):
    __tablename__ = "risk_levels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(64), nullable=False)
    min_score: Mapped[int] = mapped_column(Integer, nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False)
    color_hex: Mapped[str] = mapped_column(String(16), nullable=False)
    sla_days: Mapped[int] = mapped_column(Integer, nullable=False)
    action_guidance: Mapped[str] = mapped_column(Text, nullable=False)


class RiskTreatmentModel(Base):
    __tablename__ = "risk_treatments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class RiskModel(TimestampMixin, Base):
    __tablename__ = "risks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    threat_description: Mapped[str] = mapped_column(Text, nullable=False)
    vulnerability_description: Mapped[str] = mapped_column(Text, nullable=False)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id", ondelete="CASCADE"), nullable=False, index=True)

    inherent_likelihood: Mapped[int] = mapped_column(Integer, nullable=False)
    inherent_impact: Mapped[int] = mapped_column(Integer, nullable=False)
    inherent_score: Mapped[int] = mapped_column(Integer, nullable=False)
    inherent_level_id: Mapped[int] = mapped_column(
        ForeignKey("risk_levels.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    residual_likelihood: Mapped[int] = mapped_column(Integer, nullable=False)
    residual_impact: Mapped[int] = mapped_column(Integer, nullable=False)
    residual_score: Mapped[int] = mapped_column(Integer, nullable=False)
    residual_level_id: Mapped[int] = mapped_column(
        ForeignKey("risk_levels.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    treatment_id: Mapped[int] = mapped_column(
        ForeignKey("risk_treatments.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    treatment_plan: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    owner_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    asset: Mapped["AssetModel"] = relationship(back_populates="risks")
    inherent_level: Mapped["RiskLevelModel"] = relationship(foreign_keys=[inherent_level_id])
    residual_level: Mapped["RiskLevelModel"] = relationship(foreign_keys=[residual_level_id])
    treatment: Mapped["RiskTreatmentModel"] = relationship()
    owner: Mapped[Optional["UserModel"]] = relationship()
    control_links: Mapped[List["RiskControlLinkModel"]] = relationship(
        back_populates="risk", cascade="all, delete-orphan"
    )


class RiskControlLinkModel(Base):
    __tablename__ = "risk_control_links"
    __table_args__ = (UniqueConstraint("risk_id", "control_id", name="uq_risk_control"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    risk_id: Mapped[int] = mapped_column(ForeignKey("risks.id", ondelete="CASCADE"), nullable=False, index=True)
    control_id: Mapped[int] = mapped_column(ForeignKey("iso_controls.id", ondelete="CASCADE"), nullable=False, index=True)

    risk: Mapped["RiskModel"] = relationship(back_populates="control_links")
    control: Mapped["IsoControlModel"] = relationship()


# =============================================================================
# 4. INTEGRACION WAZUH (AUDITORIA CONTINUA 3FN)
# =============================================================================


class AlertSeverityModel(Base):
    __tablename__ = "alert_severities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(64), nullable=False)
    min_wazuh_level: Mapped[int] = mapped_column(Integer, nullable=False)
    max_wazuh_level: Mapped[int] = mapped_column(Integer, nullable=False)
    color_hex: Mapped[str] = mapped_column(String(16), nullable=False)


class WazuhMappingRuleModel(Base):
    __tablename__ = "wazuh_mapping_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    wazuh_group: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    min_rule_level: Mapped[int] = mapped_column(Integer, nullable=False)
    compliance_impact: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    control_links: Mapped[List["WazuhMappingRuleControlModel"]] = relationship(
        back_populates="mapping_rule", cascade="all, delete-orphan"
    )


class WazuhMappingRuleControlModel(Base):
    __tablename__ = "wazuh_mapping_rule_controls"
    __table_args__ = (
        UniqueConstraint("mapping_rule_id", "control_id", name="uq_mapping_rule_control"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mapping_rule_id: Mapped[int] = mapped_column(
        ForeignKey("wazuh_mapping_rules.id", ondelete="CASCADE"), nullable=False, index=True
    )
    control_id: Mapped[int] = mapped_column(
        ForeignKey("iso_controls.id", ondelete="CASCADE"), nullable=False, index=True
    )

    mapping_rule: Mapped["WazuhMappingRuleModel"] = relationship(back_populates="control_links")
    control: Mapped["IsoControlModel"] = relationship()


class WazuhAgentModel(TimestampMixin, Base):
    __tablename__ = "wazuh_agents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    wazuh_agent_id: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    ip: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    os_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    os_version: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    os_arch: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    wazuh_version: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    last_keep_alive: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    asset_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("assets.id", ondelete="SET NULL"), nullable=True
    )

    asset: Mapped[Optional["AssetModel"]] = relationship()
    alerts: Mapped[List["WazuhAlertModel"]] = relationship(back_populates="agent")
    sca_policies: Mapped[List["WazuhScaPolicyModel"]] = relationship(
        back_populates="agent", cascade="all, delete-orphan"
    )


class WazuhAlertModel(TimestampMixin, Base):
    __tablename__ = "wazuh_alerts"
    __table_args__ = (Index("ix_wazuh_alerts_timestamp_level", "event_timestamp", "rule_level"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    external_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    agent_id: Mapped[int] = mapped_column(
        ForeignKey("wazuh_agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    severity_id: Mapped[int] = mapped_column(
        ForeignKey("alert_severities.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    rule_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    rule_level: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    rule_description: Mapped[str] = mapped_column(Text, nullable=False)
    full_log: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    raw_payload: Mapped[dict] = mapped_column(JSON, nullable=False)

    agent: Mapped["WazuhAgentModel"] = relationship(back_populates="alerts")
    severity: Mapped["AlertSeverityModel"] = relationship()
    groups: Mapped[List["WazuhAlertGroupModel"]] = relationship(
        back_populates="alert", cascade="all, delete-orphan"
    )
    control_mappings: Mapped[List["AlertControlMappingModel"]] = relationship(
        back_populates="alert", cascade="all, delete-orphan"
    )


class WazuhAlertGroupModel(Base):
    """Normalizacion 1FN/3FN: cada grupo de regla Wazuh es una fila atomica."""

    __tablename__ = "wazuh_alert_groups"
    __table_args__ = (UniqueConstraint("alert_id", "group_name", name="uq_alert_group"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    alert_id: Mapped[int] = mapped_column(
        ForeignKey("wazuh_alerts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    group_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    alert: Mapped["WazuhAlertModel"] = relationship(back_populates="groups")


class AlertControlMappingModel(Base):
    __tablename__ = "alert_control_mappings"
    __table_args__ = (UniqueConstraint("alert_id", "control_id", name="uq_alert_control"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    alert_id: Mapped[int] = mapped_column(
        ForeignKey("wazuh_alerts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    control_id: Mapped[int] = mapped_column(
        ForeignKey("iso_controls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    mapping_rule_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("wazuh_mapping_rules.id", ondelete="SET NULL"), nullable=True
    )

    alert: Mapped["WazuhAlertModel"] = relationship(back_populates="control_mappings")
    control: Mapped["IsoControlModel"] = relationship()
    mapping_rule: Mapped[Optional["WazuhMappingRuleModel"]] = relationship()


class WazuhScaPolicyModel(TimestampMixin, Base):
    __tablename__ = "wazuh_sca_policies"
    __table_args__ = (UniqueConstraint("agent_id", "policy_id", name="uq_agent_sca_policy"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agent_id: Mapped[int] = mapped_column(
        ForeignKey("wazuh_agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    policy_id: Mapped[str] = mapped_column(String(128), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    total_checks: Mapped[int] = mapped_column(Integer, nullable=False)
    pass_count: Mapped[int] = mapped_column(Integer, nullable=False)
    fail_count: Mapped[int] = mapped_column(Integer, nullable=False)
    invalid_count: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    end_scan: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    agent: Mapped["WazuhAgentModel"] = relationship(back_populates="sca_policies")


# =============================================================================
# 5. INTELIGENCIA ARTIFICIAL (GROQ), REPORTES Y BITACORA DE AUDITORIA
# =============================================================================


class AiPromptTemplateModel(TimestampMixin, Base):
    __tablename__ = "ai_prompt_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    response_format: Mapped[str] = mapped_column(String(32), nullable=False)
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    user_prompt_template: Mapped[str] = mapped_column(Text, nullable=False)


class AiAnalysisModel(TimestampMixin, Base):
    __tablename__ = "ai_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    prompt_template_id: Mapped[int] = mapped_column(
        ForeignKey("ai_prompt_templates.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    requested_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    alert_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("wazuh_alerts.id", ondelete="CASCADE"), nullable=True, index=True
    )
    risk_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("risks.id", ondelete="CASCADE"), nullable=True, index=True
    )
    control_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("iso_controls.id", ondelete="CASCADE"), nullable=True, index=True
    )
    model_used: Mapped[str] = mapped_column(String(120), nullable=False)
    input_context: Mapped[dict] = mapped_column(JSON, nullable=False)
    structured_response: Mapped[dict] = mapped_column(JSON, nullable=False)
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    prompt_template: Mapped["AiPromptTemplateModel"] = relationship()
    requested_by: Mapped[Optional["UserModel"]] = relationship()


class AuditReportModel(TimestampMixin, Base):
    __tablename__ = "audit_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    compliance_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    total_alerts_snapshot: Mapped[int] = mapped_column(Integer, nullable=False)
    total_risks_snapshot: Mapped[int] = mapped_column(Integer, nullable=False)
    executive_summary: Mapped[dict] = mapped_column(JSON, nullable=False)
    generated_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    generated_by: Mapped[Optional["UserModel"]] = relationship()


class SystemAuditLogModel(Base):
    __tablename__ = "system_audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

