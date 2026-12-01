/** Vista MVC del Panel Ejecutivo: 100% gobernada por tokens CSS globales y catalogos SSOT. */

import React from "react";
import { RefreshCw } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { NavSection } from "../../../core/types/domain";
import { KpiCard } from "../../../shared/components/KpiCard";
import { ProgressBar } from "../../../shared/components/ProgressBar";
import { StatusBadge } from "../../../shared/components/StatusBadge";
import { useDashboardController } from "../controller/useDashboardController";

interface DashboardViewProps {
  onNavigate: (section: NavSection) => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({ onNavigate }) => {
  const { data, loading, syncing, syncMessage, error, handleSyncWazuh } = useDashboardController();

  if (loading && !data) {
    return <div className="py-12 text-center text-sm text-ink-muted">Cargando métricas del SGSI...</div>;
  }

  if (error && !data) {
    return (
      <div className="rounded-md border border-danger-border bg-danger-bg p-4 text-sm text-danger-text">
        {error}
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-ink">Estado de Cumplimiento y Auditoría Continua</h2>
          <p className="text-xs text-ink-secondary">
            Consolidado en tiempo real desde PostgreSQL (3FN) y telemetría de Wazuh SIEM.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleSyncWazuh}
            disabled={syncing}
            className="inline-flex items-center gap-1.5 rounded-md border border-line-strong bg-surface px-3 py-1.5 text-xs font-medium text-ink hover:bg-surface-hover disabled:opacity-50"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${syncing ? "animate-spin" : ""}`} />
            {syncing ? "Sincronizando Wazuh..." : "Sincronizar Wazuh"}
          </button>
          <button
            type="button"
            onClick={() => onNavigate("reports")}
            className="rounded-md bg-brand px-3 py-1.5 text-xs font-medium text-brand-text hover:bg-brand-hover"
          >
            Generar Informe PDF
          </button>
        </div>
      </div>

      {syncMessage && (
        <div className="rounded-md border border-line bg-surface px-4 py-2.5 text-xs text-ink-secondary">
          {syncMessage}
        </div>
      )}
      {error && (
        <div className="rounded-md border border-danger-border bg-danger-bg px-4 py-2.5 text-xs text-danger-text">
          {error}
        </div>
      )}

      {/* KPIs principales */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="Cumplimiento ISO 27001"
          value={`${data.compliance.overall_percentage}%`}
          helper={`${data.compliance.evaluated_controls} de ${data.compliance.total_controls} controles evaluados`}
          accentColor="var(--color-brand)"
        />
        <KpiCard
          label="Hardening SCA (CIS)"
          value={`${data.wazuh.average_sca_score}%`}
          helper={`${data.wazuh.active_agents}/${data.wazuh.total_agents} agentes Wazuh activos`}
          accentColor="var(--color-accent-info)"
        />
        <KpiCard
          label="Alertas Wazuh"
          value={data.wazuh.total_alerts}
          helper={`${data.wazuh.high_critical_alerts} de severidad Alta / Crítica`}
          accentColor="var(--color-accent-warning)"
        />
        <KpiCard
          label="Riesgos Activos"
          value={data.risks.total_risks}
          helper={`${data.risks.high_critical_risks} en nivel Alto / Crítico`}
          accentColor="var(--color-accent-danger)"
        />
      </div>

      {/* Cumplimiento por Dominio Anexo A */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-md border border-line bg-surface p-5 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="text-sm font-semibold text-ink">Cumplimiento por Dominio (Anexo A)</h3>
              <p className="text-xs text-ink-muted">Distribución porcentual de los 93 controles ISO/IEC 27001:2022</p>
            </div>
            <button
              type="button"
              onClick={() => onNavigate("iso")}
              className="text-xs font-medium text-brand underline underline-offset-2 hover:text-brand-hover"
            >
              Ver 93 controles
            </button>
          </div>

          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.compliance.by_theme} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
                <XAxis dataKey="theme_code" tick={{ fill: "var(--color-text-secondary)", fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fill: "var(--color-text-secondary)", fontSize: 12 }} unit="%" />
                <Tooltip
                  formatter={(val: number) => [`${val}%`, "Cumplimiento"]}
                  contentStyle={{
                    border: "1px solid var(--color-border)",
                    backgroundColor: "var(--color-surface)",
                    borderRadius: 6,
                    fontSize: 12,
                  }}
                />
                <Bar dataKey="compliance_percentage" fill="var(--color-brand)" radius={[3, 3, 0, 0]} maxBarSize={48} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 divide-y divide-line border-t border-line pt-3">
            {data.compliance.by_theme.map((theme) => (
              <div key={theme.theme_code} className="grid grid-cols-12 items-center gap-3 py-2 text-xs">
                <span className="col-span-2 font-mono font-semibold text-ink">{theme.theme_code}</span>
                <span className="col-span-4 truncate text-ink-secondary">{theme.theme_name}</span>
                <div className="col-span-4">
                  <ProgressBar value={theme.compliance_percentage} />
                </div>
                <span className="col-span-2 text-right font-mono font-medium text-ink tabular-nums">
                  {theme.compliance_percentage}% ({theme.compliant_controls}/{theme.total_controls})
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Resumen Alertas y Riesgos */}
        <div className="space-y-6">
          <div className="rounded-md border border-line bg-surface p-5">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-ink">Alertas Wazuh por Severidad</h3>
              <button
                type="button"
                onClick={() => onNavigate("wazuh")}
                className="text-xs font-medium text-brand underline underline-offset-2"
              >
                Abrir monitor
              </button>
            </div>
            {data.wazuh.alerts_by_severity.length === 0 ? (
              <p className="text-xs text-ink-muted">Sin alertas sincronizadas aún.</p>
            ) : (
              <div className="space-y-2.5">
                {data.wazuh.alerts_by_severity.map((item) => (
                  <div key={item.code} className="flex items-center justify-between text-xs">
                    <StatusBadge label={item.label} colorHex={item.color_hex} />
                    <span className="font-mono font-semibold text-ink tabular-nums">{item.count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="rounded-md border border-line bg-surface p-5">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-ink">Riesgos Residuales por Nivel</h3>
              <button
                type="button"
                onClick={() => onNavigate("risks")}
                className="text-xs font-medium text-brand underline underline-offset-2"
              >
                Ver matriz 5×5
              </button>
            </div>
            {data.risks.by_level.length === 0 ? (
              <p className="text-xs text-ink-muted">Sin riesgos registrados.</p>
            ) : (
              <div className="space-y-2.5">
                {data.risks.by_level.map((item) => (
                  <div key={item.code} className="flex items-center justify-between text-xs">
                    <StatusBadge label={item.label} colorHex={item.color_hex} />
                    <span className="font-mono font-semibold text-ink tabular-nums">{item.count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="rounded-md border border-line bg-surface p-5">
            <h3 className="mb-3 text-sm font-semibold text-ink">Políticas SCA (CIS Benchmark)</h3>
            {data.wazuh.sca_policies.length === 0 ? (
              <p className="text-xs text-ink-muted">Sin escaneos SCA sincronizados.</p>
            ) : (
              <div className="space-y-3">
                {data.wazuh.sca_policies.map((p) => (
                  <div key={`${p.agent_name}-${p.policy_id}`} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="truncate font-medium text-ink">{p.name}</span>
                      <span className="font-mono font-semibold text-ink tabular-nums">{p.score}%</span>
                    </div>
                    <ProgressBar value={p.score} colorHex="var(--color-accent-info)" />
                    <div className="flex justify-between font-mono text-[11px] text-ink-muted tabular-nums">
                      <span>Agente: {p.agent_name}</span>
                      <span>
                        OK {p.pass_count} · Fail {p.fail_count}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
