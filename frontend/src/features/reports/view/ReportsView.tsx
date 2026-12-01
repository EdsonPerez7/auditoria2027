/** Vista MVC del Centro de Informes Ejecutivos de Auditoria PDF usando tokens globales. */

import React from "react";
import { Download } from "lucide-react";
import { useReportController } from "../controller/useReportController";

export const ReportsView: React.FC = () => {
  const ctrl = useReportController();

  return (
    <div className="space-y-6">
      <div className="rounded-md border border-line bg-surface p-5">
        <h2 className="text-sm font-semibold text-ink">
          Emitir Informe Ejecutivo de Auditoría (PDF)
        </h2>
        <p className="mt-0.5 text-xs text-ink-secondary">
          Consolida el cumplimiento de los 93 controles ISO/IEC 27001:2022, resultados SCA de Wazuh, matriz de riesgos y dictamen ejecutivo redactado con Groq IA.
        </p>

        <form onSubmit={ctrl.handleGenerate} className="mt-4 space-y-3">
          <div>
            <label className="block text-xs font-medium text-ink-secondary">Título del Informe</label>
            <input
              type="text"
              required
              value={ctrl.title}
              onChange={(e) => ctrl.setTitle(e.target.value)}
              className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-2 text-sm text-ink focus:border-brand focus:outline-none"
            />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3">
            <label className="inline-flex items-center gap-2 text-xs text-ink-secondary">
              <input
                type="checkbox"
                checked={ctrl.includeAi}
                onChange={(e) => ctrl.setIncludeAi(e.target.checked)}
                className="rounded border-line-strong"
              />
              Incluir Resumen Ejecutivo y Hoja de Ruta 30 días generados con Groq IA
            </label>

            <button
              type="submit"
              disabled={ctrl.generating}
              className="inline-flex items-center gap-1.5 rounded-md bg-brand px-4 py-2 text-xs font-medium text-brand-text hover:bg-brand-hover disabled:opacity-50"
            >
              <Download className="h-3.5 w-3.5" />
              {ctrl.generating ? "Compilando PDF y análisis IA..." : "Generar y Descargar PDF"}
            </button>
          </div>
        </form>

        {ctrl.error && (
          <div className="mt-3 rounded-md border border-danger-border bg-danger-bg px-3 py-2 text-xs text-danger-text">
            {ctrl.error}
          </div>
        )}
      </div>

      <div className="overflow-hidden rounded-md border border-line bg-surface">
        <div className="border-b border-line bg-surface-muted px-4 py-3">
          <h3 className="text-sm font-semibold text-ink">
            Historial de Informes Emitidos ({ctrl.reports.length})
          </h3>
        </div>
        <div className="divide-y divide-line">
          {ctrl.loading ? (
            <div className="px-4 py-8 text-center text-xs text-ink-muted">Cargando historial...</div>
          ) : ctrl.reports.length === 0 ? (
            <div className="px-4 py-8 text-center text-xs text-ink-muted">
              No se han generado informes aún.
            </div>
          ) : (
            ctrl.reports.map((rep) => {
              const summary = rep.executive_summary as {
                overall_posture?: string;
                management_conclusion?: string;
              };
              return (
                <div key={rep.id} className="p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <span className="font-mono text-xs font-semibold text-ink-muted">
                        INF-{String(rep.id).padStart(3, "0")}
                      </span>{" "}
                      <span className="text-sm font-semibold text-ink">{rep.title}</span>
                    </div>
                    <span className="font-mono text-xs text-ink-muted tabular-nums">
                      {new Date(rep.created_at).toLocaleString()} · {rep.generated_by || "Auditor"}
                    </span>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-4 font-mono text-xs text-ink-secondary tabular-nums">
                    <span>Cumplimiento: {rep.compliance_percentage}%</span>
                    <span>Alertas: {rep.total_alerts_snapshot}</span>
                    <span>Riesgos: {rep.total_risks_snapshot}</span>
                  </div>
                  {summary?.overall_posture && (
                    <p className="mt-2 border-l-2 border-brand pl-3 text-xs leading-relaxed text-ink-secondary">
                      {summary.overall_posture}
                    </p>
                  )}
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
};
