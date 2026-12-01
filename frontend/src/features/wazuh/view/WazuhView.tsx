/** Vista MVC de Auditoria Continua con Wazuh SIEM + Dictamen Tecnico IA (Groq). */

import React from "react";
import { Check, RefreshCw } from "lucide-react";
import { useAppContext } from "../../../core/context/AppContext";
import { AiVerdictPanel } from "../../../shared/components/AiVerdictPanel";
import { Modal } from "../../../shared/components/Modal";
import { ProgressBar } from "../../../shared/components/ProgressBar";
import { StatusBadge } from "../../../shared/components/StatusBadge";
import { useWazuhController } from "../controller/useWazuhController";

export const WazuhView: React.FC = () => {
  const { catalogs } = useAppContext();
  const ctrl = useWazuhController();

  return (
    <div className="space-y-5">
      {/* Estado del Cluster y Sincronizacion */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-slate-200 bg-white p-4">
        <div className="flex flex-wrap items-center gap-4 text-xs">
          <div className="font-semibold text-slate-900">Telemetría Wazuh SIEM</div>
          <div className="flex items-center gap-1.5 font-mono">
            <span
              className={`h-2 w-2 rounded-full ${
                ctrl.health?.manager_api_ok ? "bg-emerald-600" : "bg-red-600"
              }`}
            />
            Manager API: {ctrl.health?.manager_api_ok ? "Conectado" : "Sin conexión"}
          </div>
          <div className="flex items-center gap-1.5 font-mono">
            <span
              className={`h-2 w-2 rounded-full ${
                ctrl.health?.indexer_ok ? "bg-emerald-600" : "bg-red-600"
              }`}
            />
            Indexer: {ctrl.health?.indexer_status || "desconocido"}
          </div>
        </div>

        <button
          type="button"
          onClick={ctrl.handleSync}
          disabled={ctrl.syncing}
          className="inline-flex items-center gap-1.5 rounded-md bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${ctrl.syncing ? "animate-spin" : ""}`} />
          {ctrl.syncing ? "Sincronizando..." : "Sincronizar Agentes, SCA y Alertas"}
        </button>
      </div>

      {ctrl.statusMessage && (
        <div className="rounded-md border border-slate-200 bg-white px-4 py-2.5 text-xs text-slate-700">
          {ctrl.statusMessage}
        </div>
      )}
      {ctrl.error && (
        <div className="rounded-md border border-red-200 bg-red-50 px-4 py-2.5 text-xs text-red-700">
          {ctrl.error}
        </div>
      )}

      {/* Agentes monitoreados y SCA */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {ctrl.agents.map((ag) => (
          <div key={ag.id} className="rounded-md border border-slate-200 bg-white p-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs font-semibold text-slate-500">
                    ID {ag.wazuh_agent_id}
                  </span>
                  <h3 className="text-sm font-semibold text-slate-900">{ag.name}</h3>
                </div>
                <div className="mt-1 font-mono text-xs text-slate-500">
                  {ag.os_name} {ag.os_version} ({ag.os_arch}) · IP: {ag.ip || "N/A"} · {ag.wazuh_version}
                </div>
              </div>
              <StatusBadge
                label={ag.status}
                colorHex={ag.status === "active" ? "#16A34A" : "#DC2626"}
                mono
              />
            </div>

            {ag.sca_policies.length > 0 && (
              <div className="mt-4 space-y-2.5 border-t border-slate-100 pt-3">
                {ag.sca_policies.map((p) => (
                  <div key={p.policy_id} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium text-slate-800">{p.name}</span>
                      <span className="font-mono font-semibold text-slate-900 tabular-nums">
                        {p.score}%
                      </span>
                    </div>
                    <ProgressBar value={p.score} colorHex="#0369A1" />
                    <div className="flex justify-between font-mono text-[11px] text-slate-500 tabular-nums">
                      <span>Total: {p.total_checks} checks</span>
                      <span>
                        Pass: {p.pass_count} · Fail: {p.fail_count}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Filtros de Alertas */}
      <div className="flex flex-wrap items-center gap-3 rounded-md border border-slate-200 bg-white p-3.5">
        <select
          value={ctrl.severityFilter}
          onChange={(e) => ctrl.setSeverityFilter(e.target.value)}
          className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700"
        >
          <option value="">Todas las severidades</option>
          {catalogs?.alert_severities.map((s) => (
            <option key={s.code} value={s.code}>
              {s.label} (Nivel {s.min_wazuh_level}–{s.max_wazuh_level})
            </option>
          ))}
        </select>

        <input
          type="text"
          value={ctrl.controlFilter}
          onChange={(e) => ctrl.setControlFilter(e.target.value)}
          placeholder="Filtrar por control ISO (ej. A.8.15)"
          className="w-64 rounded-md border border-slate-300 px-3 py-1.5 text-sm"
        />

        <span className="ml-auto font-mono text-xs text-slate-500 tabular-nums">
          {ctrl.alerts.length} alertas registradas
        </span>
      </div>

      {/* Tabla de alertas */}
      <div className="overflow-hidden rounded-md border border-slate-200 bg-white">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
                <th className="px-4 py-2.5">Fecha (UTC)</th>
                <th className="px-4 py-2.5">Severidad</th>
                <th className="px-4 py-2.5">Regla / Evento</th>
                <th className="px-4 py-2.5">Controles ISO Mapeados</th>
                <th className="px-4 py-2.5">Agente</th>
                <th className="px-4 py-2.5 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {ctrl.loading ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-xs text-slate-500">
                    Cargando telemetría de Wazuh...
                  </td>
                </tr>
              ) : ctrl.alerts.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-xs text-slate-500">
                    Sin alertas para los filtros seleccionados.
                  </td>
                </tr>
              ) : (
                ctrl.alerts.map((al) => (
                  <tr key={al.id} className="hover:bg-slate-50/70">
                    <td className="whitespace-nowrap px-4 py-2.5 font-mono text-xs text-slate-500 tabular-nums">
                      {new Date(al.event_timestamp).toLocaleString()}
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5">
                      <StatusBadge
                        label={`${al.severity.label} · L${al.rule_level}`}
                        colorHex={al.severity.color_hex}
                        mono
                      />
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="font-medium text-slate-900">{al.rule_description}</div>
                      <div className="mt-0.5 font-mono text-[11px] text-slate-500">
                        Regla #{al.rule_id} · Grupos: {al.rule_groups.join(", ")}
                      </div>
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="flex flex-wrap gap-1">
                        {al.mapped_iso_controls.length === 0 ? (
                          <span className="text-xs text-slate-400">—</span>
                        ) : (
                          al.mapped_iso_controls.map((c) => (
                            <span
                              key={c.code}
                              title={c.title}
                              className="rounded border border-slate-200 bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] font-medium text-slate-700"
                            >
                              {c.code}
                            </span>
                          ))
                        )}
                      </div>
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5 font-mono text-xs text-slate-600">
                      {al.agent.name}
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5 text-right">
                      <div className="inline-flex items-center gap-1.5">
                        {!al.is_acknowledged ? (
                          <button
                            type="button"
                            onClick={() => ctrl.handleAcknowledge(al.id)}
                            className="inline-flex items-center gap-1 rounded border border-slate-200 bg-white px-2 py-1 text-xs text-slate-600 hover:bg-slate-50"
                            title="Marcar alerta como revisada"
                          >
                            <Check className="h-3 w-3" />
                            OK
                          </button>
                        ) : (
                          <span className="px-1.5 font-mono text-[11px] text-slate-400">Revisada</span>
                        )}
                        <button
                          type="button"
                          onClick={() => ctrl.openAlert(al)}
                          className="rounded border border-slate-300 bg-white px-2.5 py-1 text-xs font-medium text-slate-800 hover:bg-slate-50"
                        >
                          Dictamen IA
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal de detalle y dictamen IA de la alerta */}
      <Modal
        open={Boolean(ctrl.selectedAlert)}
        onClose={ctrl.closeAlert}
        title={
          ctrl.selectedAlert
            ? `Alerta Wazuh #${ctrl.selectedAlert.rule_id} · Nivel ${ctrl.selectedAlert.rule_level}`
            : ""
        }
        subtitle={ctrl.selectedAlert?.rule_description}
        maxWidthClass="max-w-3xl"
      >
        {ctrl.selectedAlert && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3 rounded-md border border-slate-200 bg-slate-50 p-3 text-xs sm:grid-cols-3">
              <div>
                <span className="text-slate-500">Agente:</span>{" "}
                <span className="font-mono font-medium text-slate-900">
                  {ctrl.selectedAlert.agent.name}
                </span>
              </div>
              <div>
                <span className="text-slate-500">Severidad:</span>{" "}
                <StatusBadge
                  label={ctrl.selectedAlert.severity.label}
                  colorHex={ctrl.selectedAlert.severity.color_hex}
                />
              </div>
              <div>
                <span className="text-slate-500">Controles ISO:</span>{" "}
                <span className="font-mono font-medium text-slate-900">
                  {ctrl.selectedAlert.mapped_iso_controls.map((c) => c.code).join(", ") || "Ninguno"}
                </span>
              </div>
            </div>

            {ctrl.selectedAlert.full_log && (
              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Registro Técnico (Raw Log)
                </div>
                <pre className="mt-1 max-h-40 overflow-auto rounded-md border border-slate-200 bg-slate-900 p-3 font-mono text-xs text-slate-100">
                  {ctrl.selectedAlert.full_log}
                </pre>
              </div>
            )}

            <div className="flex items-center justify-between border-t border-slate-200 pt-3">
              <div className="text-xs text-slate-500">
                Análisis basado en plantilla SSOT <span className="font-mono">ANALYZE_WAZUH_ALERT</span>
              </div>
              <button
                type="button"
                disabled={ctrl.aiLoading}
                onClick={ctrl.handleAnalyzeWithAi}
                className="rounded-md bg-slate-900 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-slate-800 disabled:opacity-50"
              >
                {ctrl.aiLoading ? "Ejecutando análisis Groq..." : "Generar Dictamen Técnico (Groq IA)"}
              </button>
            </div>

            {ctrl.alertAnalyses.map((an) => (
              <AiVerdictPanel key={an.id} analysis={an} />
            ))}
          </div>
        )}
      </Modal>
    </div>
  );
};

