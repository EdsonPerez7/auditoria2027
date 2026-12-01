/** Controlador MVC de Inventario de Activos y Gestion de Riesgos (Matriz 5x5 + Asistente IA). */

import { useCallback, useEffect, useState } from "react";
import type { AiAnalysis, Asset, HeatmapCell, RiskHeatmap, RiskItem } from "../../../core/types/domain";
import { riskRepo } from "../model/riskRepo";

export function useRiskController() {
  const [assets, setAssets] = useState<Asset[]>([]);
  const [risks, setRisks] = useState<RiskItem[]>([]);
  const [heatmap, setHeatmap] = useState<RiskHeatmap | null>(null);
  const [selectedCell, setSelectedCell] = useState<HeatmapCell | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiDraft, setAiDraft] = useState<AiAnalysis | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [assetModalOpen, setAssetModalOpen] = useState(false);
  const [riskModalOpen, setRiskModalOpen] = useState(false);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [as, rk, hm] = await Promise.all([
        riskRepo.listAssets(),
        riskRepo.listRisks(),
        riskRepo.getHeatmap(),
      ]);
      setAssets(as);
      setRisks(rk);
      setHeatmap(hm);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error cargando activos y riesgos.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const handleCreateAsset = async (payload: Parameters<typeof riskRepo.createAsset>[0]) => {
    setSaving(true);
    setError(null);
    try {
      await riskRepo.createAsset(payload);
      setAssetModalOpen(false);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error registrando activo.");
    } finally {
      setSaving(false);
    }
  };

  const handleCreateRisk = async (payload: Parameters<typeof riskRepo.createRisk>[0]) => {
    setSaving(true);
    setError(null);
    try {
      await riskRepo.createRisk(payload);
      setRiskModalOpen(false);
      setAiDraft(null);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error registrando riesgo.");
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteRisk = async (id: number) => {
    try {
      await riskRepo.deleteRisk(id);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error eliminando riesgo.");
    }
  };

  const handleAssistRiskAi = async (
    assetId: number,
    threat: string,
    vulnerability: string
  ): Promise<AiAnalysis | null> => {
    setAiLoading(true);
    setError(null);
    try {
      const res = await riskRepo.assistRiskWithAi({
        asset_id: assetId,
        threat_description: threat,
        vulnerability_description: vulnerability,
      });
      setAiDraft(res);
      return res;
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error solicitando asistencia IA.");
      return null;
    } finally {
      setAiLoading(false);
    }
  };

  return {
    assets,
    risks,
    heatmap,
    selectedCell,
    setSelectedCell,
    loading,
    saving,
    aiLoading,
    aiDraft,
    setAiDraft,
    error,
    assetModalOpen,
    setAssetModalOpen,
    riskModalOpen,
    setRiskModalOpen,
    handleCreateAsset,
    handleCreateRisk,
    handleDeleteRisk,
    handleAssistRiskAi,
  };
}

