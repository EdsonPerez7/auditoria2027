/** Controlador MVC del catalogo de 93 controles ISO/IEC 27001:2022. */

import { useCallback, useEffect, useState } from "react";
import type { AiAnalysis, IsoControl } from "../../../core/types/domain";
import { isoRepo } from "../model/isoRepo";

export function useIsoController() {
  const [controls, setControls] = useState<IsoControl[]>([]);
  const [loading, setLoading] = useState(true);
  const [themeFilter, setThemeFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [search, setSearch] = useState("");
  const [automatableOnly, setAutomatableOnly] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [selectedControl, setSelectedControl] = useState<IsoControl | null>(null);
  const [saving, setSaving] = useState(false);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiRecommendation, setAiRecommendation] = useState<AiAnalysis | null>(null);

  const loadControls = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const items = await isoRepo.listControls({
        theme_code: themeFilter || undefined,
        status_code: statusFilter || undefined,
        search: search.trim() || undefined,
        automatable_only: automatableOnly || undefined,
      });
      setControls(items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error cargando controles ISO.");
    } finally {
      setLoading(false);
    }
  }, [themeFilter, statusFilter, search, automatableOnly]);

  useEffect(() => {
    void loadControls();
  }, [loadControls]);

  const openControl = async (code: string) => {
    setAiRecommendation(null);
    setError(null);
    try {
      const detail = await isoRepo.getControlDetail(code);
      setSelectedControl(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error obteniendo detalle del control.");
    }
  };

  const closeControl = () => {
    setSelectedControl(null);
    setAiRecommendation(null);
  };

  const saveAssessment = async (payload: {
    status_code: string;
    notes?: string;
    justification_soa?: string;
  }) => {
    if (!selectedControl) return;
    setSaving(true);
    setError(null);
    try {
      const updated = await isoRepo.updateAssessment(selectedControl.code, payload);
      setSelectedControl(updated);
      await loadControls();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error guardando evaluación.");
    } finally {
      setSaving(false);
    }
  };

  const addEvidence = async (payload: {
    title: string;
    description?: string;
    reference_url?: string;
    evidence_type: string;
  }) => {
    if (!selectedControl) return;
    setSaving(true);
    try {
      await isoRepo.addEvidence(selectedControl.code, payload);
      const refreshed = await isoRepo.getControlDetail(selectedControl.code);
      setSelectedControl(refreshed);
      await loadControls();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error registrando evidencia.");
    } finally {
      setSaving(false);
    }
  };

  const requestAiRecommendation = async () => {
    if (!selectedControl) return;
    setAiLoading(true);
    setError(null);
    try {
      const result = await isoRepo.recommendWithAi(selectedControl.code);
      setAiRecommendation(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error generando dictamen IA.");
    } finally {
      setAiLoading(false);
    }
  };

  return {
    controls,
    loading,
    error,
    themeFilter,
    setThemeFilter,
    statusFilter,
    setStatusFilter,
    search,
    setSearch,
    automatableOnly,
    setAutomatableOnly,
    selectedControl,
    openControl,
    closeControl,
    saving,
    saveAssessment,
    addEvidence,
    aiLoading,
    aiRecommendation,
    requestAiRecommendation,
  };
}

