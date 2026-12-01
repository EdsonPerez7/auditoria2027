/** Controlador MVC de Auditoria Continua con Wazuh y Dictamen IA (Groq). */

import { useCallback, useEffect, useState } from "react";
import type { AiAnalysis, WazuhAgent, WazuhAlert, WazuhHealth } from "../../../core/types/domain";
import { wazuhRepo } from "../model/wazuhRepo";

export function useWazuhController() {
  const [health, setHealth] = useState<WazuhHealth | null>(null);
  const [agents, setAgents] = useState<WazuhAgent[]>([]);
  const [alerts, setAlerts] = useState<WazuhAlert[]>([]);
  const [severityFilter, setSeverityFilter] = useState("");
  const [controlFilter, setControlFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [selectedAlert, setSelectedAlert] = useState<WazuhAlert | null>(null);
  const [alertAnalyses, setAlertAnalyses] = useState<AiAnalysis[]>([]);
  const [aiLoading, setAiLoading] = useState(false);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, ag, al] = await Promise.all([
        wazuhRepo.getHealth(),
        wazuhRepo.listAgents(),
        wazuhRepo.listAlerts({
          limit: 100,
          severity_code: severityFilter || undefined,
          control_code: controlFilter.trim() || undefined,
        }),
      ]);
      setHealth(h);
      setAgents(ag);
      setAlerts(al);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error cargando datos de Wazuh.");
    } finally {
      setLoading(false);
    }
  }, [severityFilter, controlFilter]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const handleSync = async () => {
    setSyncing(true);
    setStatusMessage(null);
    setError(null);
    try {
      const res = await wazuhRepo.syncNow();
      setStatusMessage(
        `Sincronizado: ${res.agents_synced} agente(s), ${res.sca_policies_synced} política(s) SCA, ${res.new_alerts_ingested} alerta(s) nueva(s), ${res.iso_control_mappings_created} mapeo(s) ISO.`
      );
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error sincronizando con Wazuh.");
    } finally {
      setSyncing(false);
    }
  };

  const openAlert = async (alert: WazuhAlert) => {
    setSelectedAlert(alert);
    setAlertAnalyses([]);
    try {
      const hist = await wazuhRepo.getAlertAnalyses(alert.id);
      setAlertAnalyses(hist);
    } catch {
      // Historial vacio o sin analisis previo
    }
  };

  const closeAlert = () => {
    setSelectedAlert(null);
    setAlertAnalyses([]);
  };

  const handleAcknowledge = async (alertId: number) => {
    try {
      const updated = await wazuhRepo.acknowledgeAlert(alertId);
      setAlerts((prev) => prev.map((a) => (a.id === alertId ? updated : a)));
      if (selectedAlert?.id === alertId) setSelectedAlert(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo reconocer la alerta.");
    }
  };

  const handleAnalyzeWithAi = async () => {
    if (!selectedAlert) return;
    setAiLoading(true);
    setError(null);
    try {
      const created = await wazuhRepo.analyzeAlertWithAi(selectedAlert.id);
      setAlertAnalyses((prev) => [created, ...prev]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error analizando alerta con Groq IA.");
    } finally {
      setAiLoading(false);
    }
  };

  return {
    health,
    agents,
    alerts,
    severityFilter,
    setSeverityFilter,
    controlFilter,
    setControlFilter,
    loading,
    syncing,
    statusMessage,
    error,
    handleSync,
    selectedAlert,
    openAlert,
    closeAlert,
    alertAnalyses,
    aiLoading,
    handleAcknowledge,
    handleAnalyzeWithAi,
  };
}

