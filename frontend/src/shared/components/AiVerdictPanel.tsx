/**
 * Panel reutilizable de Dictamen Tecnico Estructurado (Groq IA).
 * Usa exclusivamente tokens CSS globales (DESIGN_SYSTEM.md).
 */

import React from "react";
import type { AiAnalysis } from "../../core/types/domain";

interface AiVerdictPanelProps {
  analysis: AiAnalysis;
}

const FIELD_LABELS: Record<string, string> = {
  executive_summary: "Resumen Ejecutivo",
  technical_analysis: "Análisis Técnico",
  iso_impact: "Impacto Normativo ISO/IEC 27001:2022",
  recommended_severity: "Severidad Recomendada",
  remediation_steps: "Pasos de Remediación",
  suggested_iso_controls: "Controles Anexo A Sugeridos",
  verification_evidence: "Evidencia de Verificación Requerida",
  implementation_steps: "Plan de Implementación",
  required_evidences: "Evidencias Auditables Requeridas",
  wazuh_automation_tip: "Automatización / Monitoreo Continuo con Wazuh",
  estimated_effort: "Esfuerzo Estimado",
  justification: "Justificación de Evaluación",
  recommended_treatment: "Tratamiento Recomendado (ISO 27005)",
  treatment_plan: "Plan de Tratamiento",
  recommended_iso_controls: "Controles Mitigadores Sugeridos",
};

export const AiVerdictPanel: React.FC<AiVerdictPanelProps> = ({ analysis }) => {
  const entries = Object.entries(analysis.response);

  return (
    <div className="rounded-md border border-line border-l-4 border-l-brand bg-surface-muted p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line pb-2.5 text-xs text-ink-muted">
        <span className="font-semibold uppercase tracking-wider text-ink">
          Dictamen Técnico · Análisis Asistido
        </span>
        <span className="font-mono tabular-nums">
          Modelo: {analysis.model_used} · Tokens: {analysis.tokens.prompt + analysis.tokens.completion}
        </span>
      </div>

      <div className="mt-3 space-y-3">
        {entries.map(([key, value]) => {
          const label = FIELD_LABELS[key] || key.replace(/_/g, " ");
          if (Array.isArray(value)) {
            return (
              <div key={key}>
                <div className="text-xs font-semibold text-ink-secondary">{label}</div>
                <ol className="mt-1 list-decimal space-y-1 pl-5 text-sm text-ink">
                  {value.map((item, idx) => (
                    <li key={idx}>{String(item)}</li>
                  ))}
                </ol>
              </div>
            );
          }
          return (
            <div key={key}>
              <div className="text-xs font-semibold text-ink-secondary">{label}</div>
              <p className="mt-0.5 text-sm leading-relaxed text-ink">{String(value)}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
};
