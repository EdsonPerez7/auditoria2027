"""Pruebas unitarias de Dominio Puro, SSOT, Clean Architecture y Cero Hardcoding."""

import json
import os
import pathlib
import re

import pytest
import yaml

from app.core.exceptions import DomainValidationError
from app.domain.entities import (
    AlertSeverityVO,
    ComplianceStatusVO,
    RiskLevelVO,
    WazuhMappingRuleVO,
)
from app.domain.services import (
    ComplianceScoreService,
    RiskCalculatorService,
    WazuhIsoMapperService,
)

BACKEND_DIR = pathlib.Path(__file__).resolve().parents[1]
SSOT_DIR = pathlib.Path(
    os.environ.get("SSOT_DIR")
    or (BACKEND_DIR / "ssot" if (BACKEND_DIR / "ssot").exists() else BACKEND_DIR.parent / "ssot")
)
BACKEND_APP_DIR = BACKEND_DIR / "app"


def _load_ssot_risk_levels():
    data = json.loads((SSOT_DIR / "risk_methodology.json").read_text(encoding="utf-8"))
    return [
        RiskLevelVO(
            id=idx + 1,
            code=item["code"],
            label=item["label"],
            min_score=item["min_score"],
            max_score=item["max_score"],
            color_hex=item["color_hex"],
            sla_days=item["sla_days"],
        )
        for idx, item in enumerate(data["risk_levels"])
    ]


def _load_ssot_compliance_statuses():
    data = json.loads((SSOT_DIR / "system_catalogs.json").read_text(encoding="utf-8"))
    return {
        item["code"]: ComplianceStatusVO(
            id=idx + 1,
            code=item["code"],
            label=item["label"],
            weight=item["weight"],
            color_hex=item["color_hex"],
        )
        for idx, item in enumerate(data["compliance_statuses"])
    }


def _load_ssot_severities():
    data = json.loads((SSOT_DIR / "system_catalogs.json").read_text(encoding="utf-8"))
    return [
        AlertSeverityVO(
            id=idx + 1,
            code=item["code"],
            label=item["label"],
            min_wazuh_level=item["min_wazuh_level"],
            max_wazuh_level=item["max_wazuh_level"],
            color_hex=item["color_hex"],
        )
        for idx, item in enumerate(data["alert_severities"])
    ]


def test_risk_calculator_uses_ssot_thresholds():
    levels = _load_ssot_risk_levels()
    assert RiskCalculatorService.calculate(1, 2, levels).level.code == "LOW"
    assert RiskCalculatorService.calculate(3, 3, levels).level.code == "MEDIUM"
    assert RiskCalculatorService.calculate(3, 5, levels).level.code == "HIGH"
    res = RiskCalculatorService.calculate(4, 5, levels)
    assert res.score == 20
    assert res.level.code == "CRITICAL"

    with pytest.raises(DomainValidationError):
        RiskCalculatorService.calculate(0, 3, levels)
    with pytest.raises(DomainValidationError):
        RiskCalculatorService.calculate(5, 6, levels)


def test_compliance_score_excludes_not_applicable():
    statuses = _load_ssot_compliance_statuses()
    themes = [("A.5", "Organizacionales"), ("A.8", "Tecnologicos")]
    records = [
        ("A.5", statuses["COMPLIANT"]),
        ("A.5", statuses["PARTIAL"]),
        ("A.5", statuses["NOT_APPLICABLE"]),
        ("A.8", statuses["NON_COMPLIANT"]),
        ("A.8", statuses["COMPLIANT"]),
    ]
    summary = ComplianceScoreService.compute_summary(themes, records)
    assert summary.total_controls == 5
    assert summary.applicable_controls == 4
    # (1.0 + 0.5 + 0.0 + 1.0) / 4 = 2.5 / 4 = 62.5%
    assert summary.overall_percentage == 62.5
    assert summary.by_theme[0].compliance_percentage == 75.0
    assert summary.by_theme[1].compliance_percentage == 50.0


def test_wazuh_iso_mapper_dynamic_rules():
    severities = _load_ssot_severities()
    assert WazuhIsoMapperService.resolve_severity(5, severities).code == "LOW"
    assert WazuhIsoMapperService.resolve_severity(10, severities).code == "MEDIUM"
    assert WazuhIsoMapperService.resolve_severity(13, severities).code == "HIGH"
    assert WazuhIsoMapperService.resolve_severity(15, severities).code == "CRITICAL"

    rules = [
        WazuhMappingRuleVO(
            id=1,
            code="WZ_SSH",
            name="SSH",
            wazuh_group="sshd",
            min_rule_level=5,
            compliance_impact="DEGRADE",
            iso_control_ids=[10, 20],
            iso_control_codes=["A.8.5", "A.8.15"],
        )
    ]
    matched = WazuhIsoMapperService.map_alert_to_controls(["syslog", "sshd"], 7, rules)
    assert [m.control_code for m in matched] == ["A.8.5", "A.8.15"]
    # Nivel inferior al minimo no debe disparar mapeo
    assert WazuhIsoMapperService.map_alert_to_controls(["sshd"], 3, rules) == []


def test_ssot_integrity_93_iso_controls():
    iso = json.loads((SSOT_DIR / "iso27001_2022_catalog.json").read_text(encoding="utf-8"))
    mapping = json.loads((SSOT_DIR / "wazuh_iso_mapping.json").read_text(encoding="utf-8"))
    prompts = yaml.safe_load((SSOT_DIR / "ai_prompts.yaml").read_text(encoding="utf-8"))

    assert len(iso["themes"]) == 4
    assert len(iso["controls"]) == 93
    codes = {c["code"] for c in iso["controls"]}
    assert len(codes) == 93
    for rule in mapping["mapping_rules"]:
        for c in rule["iso_control_codes"]:
            assert c in codes
    assert len(prompts["templates"]) == 4


def test_clean_architecture_domain_has_no_framework_imports():
    forbidden = ("fastapi", "sqlalchemy", "httpx", "reportlab", "pydantic")
    for py_file in (BACKEND_APP_DIR / "domain").rglob("*.py"):
        content = py_file.read_text(encoding="utf-8")
        for lib in forbidden:
            assert not re.search(rf"^\s*(from|import)\s+{lib}\b", content, flags=re.MULTILINE), (
                f"Clean Architecture violation: {py_file.name} imports {lib}"
            )


def test_zero_hardcoding_no_secrets_or_ips_in_backend_code():
    forbidden_patterns = [
        r"gsk_[A-Za-z0-9]{20,}",
        r"https?://\d{1,3}(?:\.\d{1,3}){3}",
        r"MyS3cr37P450r",
        r"SecretPassword",
    ]
    for py_file in BACKEND_APP_DIR.rglob("*.py"):
        content = py_file.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            assert not re.search(pat, content), (
                f"Zero Hardcoding violation in {py_file}: matched pattern {pat}"
            )

