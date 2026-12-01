"""Entidades y Value Objects puros de Dominio (sin dependencias de frameworks)."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class RiskLevelVO:
    id: int
    code: str
    label: str
    min_score: int
    max_score: int
    color_hex: str
    sla_days: int


@dataclass(frozen=True)
class ComplianceStatusVO:
    id: int
    code: str
    label: str
    weight: Optional[float]
    color_hex: str


@dataclass(frozen=True)
class AlertSeverityVO:
    id: int
    code: str
    label: str
    min_wazuh_level: int
    max_wazuh_level: int
    color_hex: str


@dataclass(frozen=True)
class WazuhMappingRuleVO:
    id: int
    code: str
    name: str
    wazuh_group: str
    min_rule_level: int
    compliance_impact: str
    iso_control_ids: List[int]
    iso_control_codes: List[str]


@dataclass(frozen=True)
class RiskCalculationResult:
    score: int
    level: RiskLevelVO


@dataclass(frozen=True)
class ThemeComplianceMetric:
    theme_code: str
    theme_name: str
    total_controls: int
    applicable_controls: int
    evaluated_controls: int
    compliant_controls: int
    compliance_percentage: float


@dataclass(frozen=True)
class ComplianceSummary:
    total_controls: int
    applicable_controls: int
    evaluated_controls: int
    overall_percentage: float
    by_theme: List[ThemeComplianceMetric] = field(default_factory=list)


@dataclass(frozen=True)
class ExternalWazuhAgent:
    wazuh_agent_id: str
    name: str
    ip: Optional[str]
    os_name: Optional[str]
    os_version: Optional[str]
    os_arch: Optional[str]
    wazuh_version: Optional[str]
    status: str
    last_keep_alive: Optional[str]


@dataclass(frozen=True)
class ExternalWazuhScaPolicy:
    wazuh_agent_id: str
    policy_id: str
    name: str
    description: Optional[str]
    total_checks: int
    pass_count: int
    fail_count: int
    invalid_count: int
    score: float
    end_scan: Optional[str]


@dataclass(frozen=True)
class ExternalWazuhAlert:
    external_id: str
    wazuh_agent_id: str
    agent_name: str
    agent_ip: Optional[str]
    rule_id: str
    rule_level: int
    rule_description: str
    rule_groups: List[str]
    full_log: Optional[str]
    event_timestamp: datetime
    raw_payload: Dict[str, Any]


@dataclass(frozen=True)
class MatchedControlMapping:
    control_id: int
    control_code: str
    mapping_rule_id: int
    mapping_rule_code: str


@dataclass(frozen=True)
class AIInferenceOutput:
    model_used: str
    structured_response: Dict[str, Any]
    prompt_tokens: int
    completion_tokens: int

