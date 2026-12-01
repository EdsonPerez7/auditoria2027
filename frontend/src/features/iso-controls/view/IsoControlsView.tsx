/** Vista MVC de los 93 Controles ISO/IEC 27001:2022 (filtros y estados 100% desde catalogo SSOT). */

import React, { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { useAppContext } from "../../../core/context/AppContext";
import { AiVerdictPanel } from "../../../shared/components/AiVerdictPanel";
import { Modal } from "../../../shared/components/Modal";
import { StatusBadge } from "../../../shared/components/StatusBadge";
import { useIsoController } from "../controller/useIsoController";

export const IsoControlsView: React.FC = () => {
  const { catalogs } = useAppContext();
  const ctrl = useIsoController();

  const [editStatus, setEditStatus] = useState("");
  const [editNotes, setEditNotes] = useState("");
  const [editSoa, setEditSoa] = useState("");

  const [evTitle, setEvTitle] = useState("");
  const [evDesc, setEvDesc] = useState("");
  const [evUrl, setEvUrl] = useState("");

  useEffect(() => {
    if (ctrl.selectedControl) {
      setEditStatus(ctrl.selectedControl.status?.code || "");
      setEditNotes(ctrl.selectedControl.notes || "");
      setEditSoa(ctrl.selectedControl.justification_soa || "");
    }
  }, [ctrl.selectedControl]);

  const handleEvidenceSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!evTitle.trim()) return;
    await ctrl.addEvidence({
      title: evTitle.trim(),
      description: evDesc.trim() || undefined,
      reference_url: evUrl.trim() || undefined,
      evidence_type: "DOCUMENT",
    });
    setEvTitle("");
    setEvDesc("");
    setEvUrl("");
  };

  return (
    <div className="space-y-4">
      {/* Barra de filtros */}
      <div className="flex flex-wrap items-center gap-3 rounded-md border border-slate-200 bg-white p-3.5">
        <div className="relative min-w-[220px] flex-1">
          <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={ctrl.search}
            onChange={(e) => ctrl.setSearch(e.target.value)}
            placeholder="Buscar código (ej. A.8.15) o título..."
            className="w-full rounded-md border border-slate-300 py-1.5 pl-8 pr-3 text-sm focus:border-slate-900 focus:outline-none"
          />
        </div>

        <select
          value={ctrl.themeFilter}
          onChange={(e) => ctrl.setThemeFilter(e.target.value)}
          className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700"
        >
          <option value="">Todos los dominios</option>
          {catalogs?.iso_themes.map((t) => (
            <option key={t.code} value={t.code}>
              {t.code} · {t.name}
            </option>
          ))}
        </select>

        <select
          value={ctrl.statusFilter}
          onChange={(e) => ctrl.setStatusFilter(e.target.value)}
          className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700"
        >
          <option value="">Todos los estados</option>
          {catalogs?.compliance_statuses.map((s) => (
            <option key={s.code} value={s.code}>
              {s.label}
            </option>
          ))}
        </select>

        <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700">
          <input
            type="checkbox"
            checked={ctrl.automatableOnly}
            onChange={(e) => ctrl.setAutomatableOnly(e.target.checked)}
            className="rounded border-slate-300"
          />
          Solo monitoreables con Wazuh
        </label>

        <span className="ml-auto font-mono text-xs text-slate-500 tabular-nums">
          {ctrl.controls.length} controles
        </span>
      </div>

      {ctrl.error && (
        <div className="rounded-md border border-red-200 bg-red-50 px-4 py-2.5 text-xs text-red-700">
          {ctrl.error}
        </div>
      )}

      {/* Tabla densa de controles */}
      <div className="overflow-hidden rounded-md border border-slate-200 bg-white">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
                <th className="px-4 py-2.5">Código</th>
                <th className="px-4 py-2.5">Control Anexo A</th>
                <th className="px-4 py-2.5">Dominio</th>
                <th className="px-4 py-2.5">Estado</th>
                <th className="px-4 py-2.5 text-right">Alertas Wazuh</th>
                <th className="px-4 py-2.5 text-right">Evidencias</th>
                <th className="px-4 py-2.5 text-right">Acción</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {ctrl.loading ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-xs text-slate-500">
                    Cargando catálogo ISO/IEC 27001:2022...
                  </td>
                </tr>
              ) : (
                ctrl.controls.map((item) => (
                  <tr key={item.code} className="hover:bg-slate-50/70">
                    <td className="whitespace-nowrap px-4 py-2.5 font-mono text-xs font-semibold text-slate-900">
                      {item.code}
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="font-medium text-slate-900">{item.title}</div>
                      <div className="mt-0.5 line-clamp-1 text-xs text-slate-500">{item.description}</div>
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5 font-mono text-xs text-slate-600">
                      {item.theme.code}
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5">
                      {item.status && (
                        <StatusBadge label={item.status.label} colorHex={item.status.color_hex} />
                      )}
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5 text-right font-mono text-xs tabular-nums">
                      {item.linked_wazuh_alerts_count > 0 ? (
                        <span className="font-semibold text-amber-700">{item.linked_wazuh_alerts_count}</span>
                      ) : (
                        <span className="text-slate-400">0</span>
                      )}
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5 text-right font-mono text-xs text-slate-600 tabular-nums">
                      {item.evidence_count}
                    </td>
                    <td className="whitespace-nowrap px-4 py-2.5 text-right">
                      <button
                        type="button"
                        onClick={() => ctrl.openControl(item.code)}
                        className="rounded border border-slate-300 bg-white px-2.5 py-1 text-xs font-medium text-slate-800 hover:bg-slate-50"
                      >
                        Auditar
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal de auditoria del control */}
      <Modal
        open={Boolean(ctrl.selectedControl)}
        onClose={ctrl.closeControl}
        title={
          ctrl.selectedControl
            ? `${ctrl.selectedControl.code} · ${ctrl.selectedControl.title}`
            : ""
        }
        subtitle={
          ctrl.selectedControl
            ? `${ctrl.selectedControl.theme.code} ${ctrl.selectedControl.theme.name} · Tipo: ${ctrl.selectedControl.control_type}`
            : ""
        }
        maxWidthClass="max-w-3xl"
      >
        {ctrl.selectedControl && (
          <div className="space-y-5">
            <p className="text-sm text-slate-700">{ctrl.selectedControl.description}</p>

            {/* Formulario de evaluacion */}
            <div className="space-y-3 rounded-md border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs font-semibold uppercase tracking-wider text-slate-600">
                Evaluación de Cumplimiento (Declaración de Aplicabilidad)
              </div>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-medium text-slate-700">Estado</label>
                  <select
                    value={editStatus}
                    onChange={(e) => setEditStatus(e.target.value)}
                    className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm"
                  >
                    {catalogs?.compliance_statuses.map((st) => (
                      <option key={st.code} value={st.code}>
                        {st.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-700">
                    Justificación SoA (opcional)
                  </label>
                  <input
                    type="text"
                    value={editSoa}
                    onChange={(e) => setEditSoa(e.target.value)}
                    placeholder="Justificación de inclusión/exclusión"
                    className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700">Notas de auditoría</label>
                <textarea
                  rows={2}
                  value={editNotes}
                  onChange={(e) => setEditNotes(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm"
                />
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <button
                  type="button"
                  disabled={ctrl.aiLoading}
                  onClick={ctrl.requestAiRecommendation}
                  className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 hover:bg-slate-100 disabled:opacity-50"
                >
                  {ctrl.aiLoading
                    ? "Generando plan técnico (Groq)..."
                    : "Generar Plan de Implementación (IA)"}
                </button>
                <button
                  type="button"
                  disabled={ctrl.saving}
                  onClick={() =>
                    ctrl.saveAssessment({
                      status_code: editStatus,
                      notes: editNotes || undefined,
                      justification_soa: editSoa || undefined,
                    })
                  }
                  className="rounded-md bg-slate-900 px-4 py-1.5 text-xs font-medium text-white hover:bg-slate-800 disabled:opacity-50"
                >
                  {ctrl.saving ? "Guardando..." : "Guardar Evaluación"}
                </button>
              </div>
            </div>

            {ctrl.aiRecommendation && <AiVerdictPanel analysis={ctrl.aiRecommendation} />}

            {/* Evidencias */}
            <div className="space-y-3 border-t border-slate-200 pt-4">
              <div className="text-xs font-semibold uppercase tracking-wider text-slate-600">
                Evidencias Auditables ({ctrl.selectedControl.evidences?.length || 0})
              </div>
              {ctrl.selectedControl.evidences && ctrl.selectedControl.evidences.length > 0 ? (
                <ul className="divide-y divide-slate-100 rounded-md border border-slate-200">
                  {ctrl.selectedControl.evidences.map((ev) => (
                    <li key={ev.id} className="px-3.5 py-2.5 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-slate-900">{ev.title}</span>
                        <span className="font-mono text-[11px] text-slate-500">
                          {new Date(ev.created_at).toLocaleDateString()}
                        </span>
                      </div>
                      {ev.description && <p className="mt-0.5 text-slate-600">{ev.description}</p>}
                      {ev.reference_url && (
                        <a
                          href={ev.reference_url}
                          target="_blank"
                          rel="noreferrer"
                          className="mt-1 inline-block font-mono text-[11px] text-blue-700 underline"
                        >
                          {ev.reference_url}
                        </a>
                      )}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-slate-500">Aún no se registran evidencias para este control.</p>
              )}

              <form onSubmit={handleEvidenceSubmit} className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                <input
                  type="text"
                  required
                  value={evTitle}
                  onChange={(e) => setEvTitle(e.target.value)}
                  placeholder="Título de evidencia *"
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                />
                <input
                  type="text"
                  value={evDesc}
                  onChange={(e) => setEvDesc(e.target.value)}
                  placeholder="Descripción breve"
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                />
                <div className="flex gap-2">
                  <input
                    type="url"
                    value={evUrl}
                    onChange={(e) => setEvUrl(e.target.value)}
                    placeholder="URL / Referencia"
                    className="min-w-0 flex-1 rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                  />
                  <button
                    type="submit"
                    disabled={ctrl.saving}
                    className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 hover:bg-slate-50"
                  >
                    Agregar
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};

