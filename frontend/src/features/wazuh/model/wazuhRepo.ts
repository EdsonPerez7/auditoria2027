/** Modelo/Repositorio HTTP del modulo Wazuh SIEM / Auditoria Continua. */

import { apiClient } from "../../../core/http/apiClient";
import type {
  AiAnalysis,
  WazuhAgent,
  WazuhAlert,
  WazuhHealth,
  WazuhSyncResult,
} from "../../../core/types/domain";

export const wazuhRepo = {
  getHealth: () => apiClient.request<WazuhHealth>("/wazuh/health"),
  syncNow: () => apiClient.request<WazuhSyncResult>("/wazuh/sync", { method: "POST" }),
  listAgents: () => apiClient.request<WazuhAgent[]>("/wazuh/agents"),
  listAlerts: (filters: { limit?: number; severity_code?: string; control_code?: string }) =>
    apiClient.request<WazuhAlert[]>("/wazuh/alerts", { query: filters }),
  acknowledgeAlert: (alertId: number) =>
    apiClient.request<WazuhAlert>(`/wazuh/alerts/${alertId}/acknowledge`, { method: "POST" }),
  analyzeAlertWithAi: (alertId: number) =>
    apiClient.request<AiAnalysis>(`/ai/analyze-alert/${alertId}`, { method: "POST" }),
  getAlertAnalyses: (alertId: number) =>
    apiClient.request<AiAnalysis[]>("/ai/analyses", { query: { alert_id: alertId, limit: 5 } }),
};

