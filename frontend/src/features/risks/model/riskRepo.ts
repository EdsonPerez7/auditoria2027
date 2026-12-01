/** Modelo/Repositorio HTTP de Activos y Matriz de Riesgos ISO 27005. */

import { apiClient } from "../../../core/http/apiClient";
import type { AiAnalysis, Asset, RiskHeatmap, RiskItem } from "../../../core/types/domain";

export const riskRepo = {
  listAssets: () => apiClient.request<Asset[]>("/assets"),
  createAsset: (payload: {
    code: string;
    name: string;
    description?: string;
    asset_type_code: string;
    criticality_code: string;
    hostname_or_ip?: string;
    environment: string;
    iso_control_codes: string[];
  }) => apiClient.request<Asset>("/assets", { method: "POST", body: payload }),
  deleteAsset: (id: number) => apiClient.request(`/assets/${id}`, { method: "DELETE" }),

  listRisks: () => apiClient.request<RiskItem[]>("/risks"),
  getHeatmap: () => apiClient.request<RiskHeatmap>("/risks/heatmap"),
  createRisk: (payload: {
    code: string;
    title: string;
    threat_description: string;
    vulnerability_description: string;
    asset_id: number;
    inherent_likelihood: number;
    inherent_impact: number;
    residual_likelihood: number;
    residual_impact: number;
    treatment_code: string;
    treatment_plan?: string;
    iso_control_codes: string[];
  }) => apiClient.request<RiskItem>("/risks", { method: "POST", body: payload }),
  deleteRisk: (id: number) => apiClient.request(`/risks/${id}`, { method: "DELETE" }),

  assistRiskWithAi: (payload: {
    asset_id: number;
    threat_description: string;
    vulnerability_description: string;
  }) => apiClient.request<AiAnalysis>("/ai/assist-risk", { method: "POST", body: payload }),
};

