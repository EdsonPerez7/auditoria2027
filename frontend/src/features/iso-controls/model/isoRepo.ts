/** Modelo/Repositorio HTTP del modulo de Controles ISO/IEC 27001:2022. */

import { apiClient } from "../../../core/http/apiClient";
import type { AiAnalysis, ControlEvidence, IsoControl } from "../../../core/types/domain";

export const isoRepo = {
  listControls: (filters: {
    theme_code?: string;
    status_code?: string;
    search?: string;
    automatable_only?: boolean;
  }) => apiClient.request<IsoControl[]>("/iso-controls", { query: filters }),

  getControlDetail: (code: string) => apiClient.request<IsoControl>(`/iso-controls/${code}`),

  updateAssessment: (
    code: string,
    payload: { status_code: string; notes?: string; justification_soa?: string }
  ) => apiClient.request<IsoControl>(`/iso-controls/${code}/assessment`, { method: "PUT", body: payload }),

  addEvidence: (
    code: string,
    payload: { title: string; description?: string; reference_url?: string; evidence_type: string }
  ) =>
    apiClient.request<ControlEvidence>(`/iso-controls/${code}/evidences`, {
      method: "POST",
      body: payload,
    }),

  recommendWithAi: (code: string) =>
    apiClient.request<AiAnalysis>(`/ai/recommend-control/${code}`, { method: "POST" }),
};

