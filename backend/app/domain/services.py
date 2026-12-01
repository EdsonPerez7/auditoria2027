"""Servicios puros de Dominio: logica de negocio sin hardcoding ni frameworks."""

from typing import Dict, Iterable, List, Sequence, Tuple

from app.core.exceptions import DomainValidationError
from app.domain.entities import (
    AlertSeverityVO,
    ComplianceStatusVO,
    ComplianceSummary,
    MatchedControlMapping,
    RiskCalculationResult,
    RiskLevelVO,
    ThemeComplianceMetric,
    WazuhMappingRuleVO,
)


class RiskCalculatorService:
    """Calcula puntuacion y nivel de riesgo usando escalas del catalogo SSOT."""

    @staticmethod
    def calculate(
        likelihood: int,
        impact: int,
        risk_levels: Sequence[RiskLevelVO],
        min_scale: int = 1,
        max_scale: int = 5,
    ) -> RiskCalculationResult:
        if not (min_scale <= likelihood <= max_scale):
            raise DomainValidationError(
                f"La probabilidad ({likelihood}) debe estar entre {min_scale} y {max_scale}."
            )
        if not (min_scale <= impact <= max_scale):
            raise DomainValidationError(
                f"El impacto ({impact}) debe estar entre {min_scale} y {max_scale}."
            )
        if not risk_levels:
            raise DomainValidationError("Catalogo de niveles de riesgo vacio.")

        score = likelihood * impact
        for level in risk_levels:
            if level.min_score <= score <= level.max_score:
                return RiskCalculationResult(score=score, level=level)

        raise DomainValidationError(
            f"No existe un nivel de riesgo configurado para el puntaje {score}."
        )


class ComplianceScoreService:
    """Calcula el porcentaje de cumplimiento global y por tema usando pesos del catalogo SSOT."""

    @staticmethod
    def compute_summary(
        themes: Sequence[Tuple[str, str]],
        control_records: Iterable[Tuple[str, ComplianceStatusVO]],
    ) -> ComplianceSummary:
        # control_records: iterable de (theme_code, ComplianceStatusVO)
        theme_buckets: Dict[str, List[ComplianceStatusVO]] = {code: [] for code, _ in themes}
        for theme_code, status in control_records:
            theme_buckets.setdefault(theme_code, []).append(status)

        theme_metrics: List[ThemeComplianceMetric] = []
        total_all = 0
        total_applicable = 0
        total_evaluated = 0
        total_weight_sum = 0.0

        for theme_code, theme_name in themes:
            statuses = theme_buckets.get(theme_code, [])
            t_total = len(statuses)
            applicable = [s for s in statuses if s.weight is not None]
            t_applicable = len(applicable)
            t_weight_sum = sum(s.weight for s in applicable if s.weight is not None)
            t_compliant = sum(1 for s in applicable if s.weight is not None and s.weight >= 1.0)
            # Evaluado: cualquier control cuyo codigo no sea el estado inicial sin peso positivo
            # o cuyo weight > 0 o sea explícitamente distinto al ultimo no evaluado.
            # Mas preciso: cualquier control con evaluacion explicita (lo pasamos desde app o contamos != NOT_EVALUATED)
            t_evaluated = sum(1 for s in statuses if s.code != "NOT_EVALUATED")
            t_pct = round((t_weight_sum / t_applicable) * 100.0, 2) if t_applicable > 0 else 0.0

            theme_metrics.append(
                ThemeComplianceMetric(
                    theme_code=theme_code,
                    theme_name=theme_name,
                    total_controls=t_total,
                    applicable_controls=t_applicable,
                    evaluated_controls=t_evaluated,
                    compliant_controls=t_compliant,
                    compliance_percentage=t_pct,
                )
            )
            total_all += t_total
            total_applicable += t_applicable
            total_evaluated += t_evaluated
            total_weight_sum += t_weight_sum

        overall_pct = round((total_weight_sum / total_applicable) * 100.0, 2) if total_applicable > 0 else 0.0

        return ComplianceSummary(
            total_controls=total_all,
            applicable_controls=total_applicable,
            evaluated_controls=total_evaluated,
            overall_percentage=overall_pct,
            by_theme=theme_metrics,
        )


class WazuhIsoMapperService:
    """Clasifica severidad y correlaciona alertas Wazuh con controles ISO 27001 usando reglas del catalogo."""

    @staticmethod
    def resolve_severity(rule_level: int, severities: Sequence[AlertSeverityVO]) -> AlertSeverityVO:
        if not severities:
            raise DomainValidationError("Catalogo de severidades de alertas vacio.")
        for sev in severities:
            if sev.min_wazuh_level <= rule_level <= sev.max_wazuh_level:
                return sev
        # Fallback determinista al nivel mas cercano ordenado por min_wazuh_level
        ordered = sorted(severities, key=lambda s: s.min_wazuh_level)
        return ordered[-1] if rule_level > ordered[-1].max_wazuh_level else ordered[0]

    @staticmethod
    def map_alert_to_controls(
        rule_groups: Sequence[str],
        rule_level: int,
        mapping_rules: Sequence[WazuhMappingRuleVO],
    ) -> List[MatchedControlMapping]:
        normalized_groups = {g.strip().lower() for g in rule_groups if g}
        matches: Dict[int, MatchedControlMapping] = {}

        for rule in mapping_rules:
            if rule_level < rule.min_rule_level:
                continue
            if rule.wazuh_group.lower() in normalized_groups:
                for control_id, control_code in zip(rule.iso_control_ids, rule.iso_control_codes):
                    if control_id not in matches:
                        matches[control_id] = MatchedControlMapping(
                            control_id=control_id,
                            control_code=control_code,
                            mapping_rule_id=rule.id,
                            mapping_rule_code=rule.code,
                        )
        return list(matches.values())

