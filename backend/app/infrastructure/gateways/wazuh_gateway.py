"""Adaptador de infraestructura para Wazuh Manager API e Indexer (OpenSearch)."""

from datetime import datetime, timezone
from typing import Any, Dict, List

import httpx

from app.core.config import Settings
from app.core.exceptions import ExternalGatewayError
from app.domain.entities import (
    ExternalWazuhAgent,
    ExternalWazuhAlert,
    ExternalWazuhScaPolicy,
)
from app.domain.ports import IWazuhGateway


def _parse_iso_dt(raw: str | None) -> datetime:
    if not raw:
        return datetime.now(timezone.utc)
    normalized = raw.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(normalized)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return datetime.now(timezone.utc)


class WazuhHttpGateway(IWazuhGateway):
    """Implementacion concreta de IWazuhGateway usando httpx asincrono."""

    def __init__(self, settings: Settings):
        self._settings = settings

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            verify=self._settings.WAZUH_VERIFY_SSL,
            timeout=self._settings.WAZUH_REQUEST_TIMEOUT_SECONDS,
        )

    async def _get_api_token(self, client: httpx.AsyncClient) -> str:
        url = f"{self._settings.WAZUH_API_URL}/security/user/authenticate"
        try:
            resp = await client.post(
                url,
                auth=(self._settings.WAZUH_API_USER, self._settings.WAZUH_API_PASSWORD),
                params={"raw": "true"},
            )
            resp.raise_for_status()
            token = resp.text.strip()
            if not token:
                raise ExternalGatewayError("Wazuh API devolvio un token JWT vacio.")
            return token
        except httpx.HTTPError as exc:
            raise ExternalGatewayError(f"Error autenticando contra Wazuh Manager API: {exc}") from exc

    async def fetch_agents(self) -> List[ExternalWazuhAgent]:
        async with self._client() as client:
            token = await self._get_api_token(client)
            try:
                resp = await client.get(
                    f"{self._settings.WAZUH_API_URL}/agents",
                    headers={"Authorization": f"Bearer {token}"},
                    params={"limit": 500},
                )
                resp.raise_for_status()
                items = resp.json().get("data", {}).get("affected_items", [])
            except httpx.HTTPError as exc:
                raise ExternalGatewayError(f"Error obteniendo agentes desde Wazuh: {exc}") from exc

        agents: List[ExternalWazuhAgent] = []
        for item in items:
            os_info = item.get("os") or {}
            agents.append(
                ExternalWazuhAgent(
                    wazuh_agent_id=str(item.get("id", "000")),
                    name=str(item.get("name", "unknown")),
                    ip=item.get("ip") or item.get("registerIP"),
                    os_name=os_info.get("name"),
                    os_version=os_info.get("version"),
                    os_arch=os_info.get("arch"),
                    wazuh_version=item.get("version"),
                    status=str(item.get("status", "unknown")),
                    last_keep_alive=item.get("lastKeepAlive"),
                )
            )
        return agents

    async def fetch_sca_policies(self, wazuh_agent_id: str) -> List[ExternalWazuhScaPolicy]:
        async with self._client() as client:
            token = await self._get_api_token(client)
            try:
                resp = await client.get(
                    f"{self._settings.WAZUH_API_URL}/sca/{wazuh_agent_id}",
                    headers={"Authorization": f"Bearer {token}"},
                )
                if resp.status_code == 404:
                    return []
                resp.raise_for_status()
                items = resp.json().get("data", {}).get("affected_items", [])
            except httpx.HTTPError as exc:
                raise ExternalGatewayError(
                    f"Error obteniendo politicas SCA para agente {wazuh_agent_id}: {exc}"
                ) from exc

        policies: List[ExternalWazuhScaPolicy] = []
        for item in items:
            policies.append(
                ExternalWazuhScaPolicy(
                    wazuh_agent_id=wazuh_agent_id,
                    policy_id=str(item.get("policy_id", "unknown")),
                    name=str(item.get("name", "Unnamed Policy")),
                    description=item.get("description"),
                    total_checks=int(item.get("total_checks", 0)),
                    pass_count=int(item.get("pass", 0)),
                    fail_count=int(item.get("fail", 0)),
                    invalid_count=int(item.get("invalid", 0)),
                    score=float(item.get("score", 0.0)),
                    end_scan=item.get("end_scan"),
                )
            )
        return policies

    async def fetch_recent_alerts(self, limit: int, min_level: int) -> List[ExternalWazuhAlert]:
        query = {
            "size": limit,
            "sort": [{"timestamp": {"order": "desc"}}],
            "query": {
                "range": {
                    "rule.level": {"gte": min_level}
                }
            },
        }
        async with self._client() as client:
            try:
                resp = await client.post(
                    f"{self._settings.WAZUH_INDEXER_URL}/wazuh-alerts-*/_search",
                    auth=(self._settings.WAZUH_INDEXER_USER, self._settings.WAZUH_INDEXER_PASSWORD),
                    json=query,
                )
                if resp.status_code == 404:
                    return []
                resp.raise_for_status()
                hits = resp.json().get("hits", {}).get("hits", [])
            except httpx.HTTPError as exc:
                raise ExternalGatewayError(f"Error consultando alertas en Wazuh Indexer: {exc}") from exc

        alerts: List[ExternalWazuhAlert] = []
        for hit in hits:
            src = hit.get("_source", {})
            rule = src.get("rule", {})
            agent = src.get("agent", {})
            groups = rule.get("groups") or []
            alerts.append(
                ExternalWazuhAlert(
                    external_id=str(hit.get("_id") or src.get("id")),
                    wazuh_agent_id=str(agent.get("id", "000")),
                    agent_name=str(agent.get("name", "wazuh.manager")),
                    agent_ip=agent.get("ip"),
                    rule_id=str(rule.get("id", "0")),
                    rule_level=int(rule.get("level", 0)),
                    rule_description=str(rule.get("description", "Sin descripcion")),
                    rule_groups=[str(g) for g in groups],
                    full_log=src.get("full_log"),
                    event_timestamp=_parse_iso_dt(src.get("timestamp")),
                    raw_payload=src,
                )
            )
        return alerts

    async def health_check(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {
            "manager_api_ok": False,
            "indexer_ok": False,
            "indexer_status": None,
        }
        async with self._client() as client:
            try:
                token = await self._get_api_token(client)
                result["manager_api_ok"] = bool(token)
            except Exception as exc:
                result["manager_error"] = str(exc)
            try:
                resp = await client.get(
                    f"{self._settings.WAZUH_INDEXER_URL}/_cluster/health",
                    auth=(self._settings.WAZUH_INDEXER_USER, self._settings.WAZUH_INDEXER_PASSWORD),
                )
                if resp.status_code == 200:
                    data = resp.json()
                    result["indexer_ok"] = True
                    result["indexer_status"] = data.get("status")
            except Exception as exc:
                result["indexer_error"] = str(exc)
        return result

