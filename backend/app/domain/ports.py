"""Puertos (Interfaces abstractas) de Clean Architecture para Gateways externos."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from app.domain.entities import (
    AIInferenceOutput,
    ExternalWazuhAgent,
    ExternalWazuhAlert,
    ExternalWazuhScaPolicy,
)


class IWazuhGateway(ABC):
    """Puerto para consumir telemetria en tiempo real desde Wazuh Manager API e Indexer."""

    @abstractmethod
    async def fetch_agents(self) -> List[ExternalWazuhAgent]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_sca_policies(self, wazuh_agent_id: str) -> List[ExternalWazuhScaPolicy]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_recent_alerts(self, limit: int, min_level: int) -> List[ExternalWazuhAlert]:
        raise NotImplementedError

    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        raise NotImplementedError


class IAIAnalyzerGateway(ABC):
    """Puerto para analisis inteligente con LLM externo (Groq)."""

    @abstractmethod
    async def analyze_json(self, system_prompt: str, user_prompt: str) -> AIInferenceOutput:
        raise NotImplementedError


class IPDFReportRenderer(ABC):
    """Puerto para renderizar informes ejecutivos de auditoria en formato PDF."""

    @abstractmethod
    def render_audit_report(self, report_data: Dict[str, Any]) -> bytes:
        raise NotImplementedError

