/** Modelo/Repositorio HTTP del Dashboard Ejecutivo. */

import { apiClient } from "../../../core/http/apiClient";
import type { DashboardData, WazuhSyncResult } from "../../../core/types/domain";

export const dashboardRepo = {
  getDashboard: () => apiClient.request<DashboardData>("/dashboard"),
  syncWazuh: () => apiClient.request<WazuhSyncResult>("/wazuh/sync", { method: "POST" }),
};

