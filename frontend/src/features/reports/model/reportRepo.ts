/** Modelo/Repositorio HTTP del Centro de Informes Ejecutivos PDF. */

import { apiClient } from "../../../core/http/apiClient";
import type { AuditReportRecord } from "../../../core/types/domain";

export const reportRepo = {
  listReports: () => apiClient.request<AuditReportRecord[]>("/reports"),
  generateAndDownloadPdf: (title: string, includeAiSummary: boolean) =>
    apiClient.downloadBlob(
      "/reports/generate-pdf",
      { title, include_ai_summary: includeAiSummary },
      "informe_auditoria_iso27001.pdf"
    ),
};

