/**
 * Panel reutilizable de Dictamen Tecnico Estructurado (Groq IA).
 * Sigue DESIGN_SYSTEM.md: aspecto de nota tecnica de auditoria, sin burbujas de chat ni brillos.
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
    <div className="rounded-md border border-slate-200 border-l-4 border-l-slate-800 bg-slate-50/70 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-2.5 text-xs text-slate-500">
        <span className="font-semibold uppercase tracking-wider text-slate-700">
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
                <div className="text-xs font-semibold text-slate-700">{label}</div>
                <ol className="mt-1 list-decimal space-y-1 pl-5 text-sm text-slate-800">
                  {value.map((item, idx) => (
                    <li key={idx}>{String(item)}</li>
                  ))}
                </ol>
              </div>
            );
          }
          return (
            <div key={key}>
              <div className="text-xs font-semibold text-slate-700">{label}</div>
              <p className="mt-0.5 text-sm leading-relaxed text-slate-800">{String(value)}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
};

