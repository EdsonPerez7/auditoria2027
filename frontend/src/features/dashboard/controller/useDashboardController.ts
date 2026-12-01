/** Controlador MVC del Panel Ejecutivo. */

import { useCallback, useEffect, useState } from "react";
import type { DashboardData, WazuhSyncResult } from "../../../core/types/domain";
import { dashboardRepo } from "../model/dashboardRepo";

export function useDashboardController() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [syncMessage, setSyncMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await dashboardRepo.getDashboard();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error cargando dashboard.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const handleSyncWazuh = async () => {
    setSyncing(true);
    setSyncMessage(null);
    setError(null);
    try {
      const res: WazuhSyncResult = await dashboardRepo.syncWazuh();
      setSyncMessage(
        `Sincronización completada: ${res.agents_synced} agente(s), ${res.sca_policies_synced} política(s) SCA, ${res.new_alerts_ingested} alerta(s) nueva(s).`
      );
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error sincronizando Wazuh.");
    } finally {
      setSyncing(false);
    }
  };

  return { data, loading, syncing, syncMessage, error, reload: load, handleSyncWazuh };
}

