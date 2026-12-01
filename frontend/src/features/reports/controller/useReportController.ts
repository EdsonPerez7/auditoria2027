/** Controlador MVC de Informes Ejecutivos de Auditoria PDF. */

import { useCallback, useEffect, useState } from "react";
import type { AuditReportRecord } from "../../../core/types/domain";
import { reportRepo } from "../model/reportRepo";

export function useReportController() {
  const [reports, setReports] = useState<AuditReportRecord[]>([]);
  const [title, setTitle] = useState("Informe Ejecutivo de Auditoría Continua ISO/IEC 27001:2022");
  const [includeAi, setIncludeAi] = useState(true);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setReports(await reportRepo.listReports());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error cargando historial de informes.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setGenerating(true);
    setError(null);
    try {
      await reportRepo.generateAndDownloadPdf(title.trim(), includeAi);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error generando informe PDF.");
    } finally {
      setGenerating(false);
    }
  };

  return { reports, title, setTitle, includeAi, setIncludeAi, loading, generating, error, handleGenerate };
}

