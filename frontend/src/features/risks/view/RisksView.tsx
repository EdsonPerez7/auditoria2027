/** Vista MVC de Activos de Informacion y Matriz de Riesgos 5x5 usando tokens globales y SSOT. */

import React, { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { useAppContext } from "../../../core/context/AppContext";
import { AiVerdictPanel } from "../../../shared/components/AiVerdictPanel";
import { Modal } from "../../../shared/components/Modal";
import { StatusBadge } from "../../../shared/components/StatusBadge";
import { useRiskController } from "../controller/useRiskController";

export const RisksView: React.FC = () => {
  const { catalogs } = useAppContext();
  const ctrl = useRiskController();

  const [assetCode, setAssetCode] = useState("");
  const [assetName, setAssetName] = useState("");
  const [assetDesc, setAssetDesc] = useState("");
  const [assetType, setAssetType] = useState(catalogs?.asset_types[0]?.code || "SERVER");
  const [assetCrit, setAssetCrit] = useState(catalogs?.asset_criticalities[2]?.code || "HIGH");
  const [assetHost, setAssetHost] = useState("");
  const [assetControls, setAssetControls] = useState("A.8.9, A.8.15");

  const [riskCode, setRiskCode] = useState("");
  const [riskTitle, setRiskTitle] = useState("");
  const [riskAssetId, setRiskAssetId] = useState<number>(0);
  const [threat, setThreat] = useState("");
  const [vuln, setVuln] = useState("");
  const [inhL, setInhL] = useState(4);
  const [inhI, setInhI] = useState(4);
  const [resL, setResL] = useState(2);
  const [resI, setResI] = useState(3);
  const [treatment, setTreatment] = useState(catalogs?.risk_treatments[0]?.code || "MITIGATE");
  const [plan, setPlan] = useState("");
  const [riskControls, setRiskControls] = useState("A.8.8, A.8.9");

  const openRiskModal = () => {
    if (ctrl.assets.length > 0 && riskAssetId === 0) {
      setRiskAssetId(ctrl.assets[0].id);
    }
    ctrl.setAiDraft(null);
    ctrl.setRiskModalOpen(true);
  };

  const triggerAiAssist = async () => {
    const targetAssetId = riskAssetId || ctrl.assets[0]?.id;
    if (!targetAssetId || !threat.trim() || !vuln.trim()) return;
    const res = await ctrl.handleAssistRiskAi(targetAssetId, threat.trim(), vuln.trim());
    if (res?.response) {
      const r = res.response;
      if (typeof r.suggested_likelihood === "number") setInhL(r.suggested_likelihood);
      if (typeof r.suggested_impact === "number") setInhI(r.suggested_impact);
      if (typeof r.expected_residual_likelihood === "number") setResL(r.expected_residual_likelihood);
      if (typeof r.expected_residual_impact === "number") setResI(r.expected_residual_impact);
      if (typeof r.recommended_treatment === "string") setTreatment(r.recommended_treatment);
      if (typeof r.treatment_plan === "string") setPlan(r.treatment_plan);
      if (Array.isArray(r.recommended_iso_controls)) {
        setRiskControls(r.recommended_iso_controls.join(", "));
      }
    }
  };

  const submitAsset = async (e: React.FormEvent) => {
    e.preventDefault();
    await ctrl.handleCreateAsset({
      code: assetCode,
      name: assetName,
      description: assetDesc || undefined,
      asset_type_code: assetType,
      criticality_code: assetCrit,
      hostname_or_ip: assetHost || undefined,
      environment: "PRODUCTION",
      iso_control_codes: assetControls
        .split(",")
        .map((c) => c.trim())
        .filter(Boolean),
    });
    setAssetCode("");
    setAssetName("");
    setAssetDesc("");
    setAssetHost("");
  };

  const submitRisk = async (e: React.FormEvent) => {
    e.preventDefault();
    const targetAssetId = riskAssetId || ctrl.assets[0]?.id;
    if (!targetAssetId) return;
    await ctrl.handleCreateRisk({
      code: riskCode,
      title: riskTitle,
      threat_description: threat,
      vulnerability_description: vuln,
      asset_id: targetAssetId,
      inherent_likelihood: inhL,
      inherent_impact: inhI,
      residual_likelihood: resL,
      residual_impact: resI,
      treatment_code: treatment,
      treatment_plan: plan || undefined,
      iso_control_codes: riskControls
        .split(",")
        .map((c) => c.trim())
        .filter(Boolean),
    });
    setRiskCode("");
    setRiskTitle("");
    setThreat("");
    setVuln("");
    setPlan("");
  };

  const likelihoodRows = [5, 4, 3, 2, 1];
  const impactCols = [1, 2, 3, 4, 5];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-ink">
            Gestión de Activos y Matriz de Riesgos (ISO/IEC 27005)
          </h2>
          <p className="text-xs text-ink-secondary">
            Escalas, umbrales y colores cargados dinámicamente desde el Archivo de la Verdad SSOT.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => ctrl.setAssetModalOpen(true)}
            className="inline-flex items-center gap-1.5 rounded-md border border-line-strong bg-surface px-3 py-1.5 text-xs font-medium text-ink hover:bg-surface-hover"
          >
            <Plus className="h-3.5 w-3.5" />
            Nuevo Activo
          </button>
          <button
            type="button"
            onClick={openRiskModal}
            disabled={ctrl.assets.length === 0}
            className="inline-flex items-center gap-1.5 rounded-md bg-brand px-3 py-1.5 text-xs font-medium text-brand-text hover:bg-brand-hover disabled:opacity-50"
          >
            <Plus className="h-3.5 w-3.5" />
            Registrar Riesgo
          </button>
        </div>
      </div>

      {ctrl.error && (
        <div className="rounded-md border border-danger-border bg-danger-bg px-4 py-2.5 text-xs text-danger-text">
          {ctrl.error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-md border border-line bg-surface p-5 lg:col-span-6">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="text-sm font-semibold text-ink">Mapa de Calor de Riesgo Residual (5×5)</h3>
              <p className="text-xs text-ink-muted">Eje vertical: Probabilidad (1–5) · Eje horizontal: Impacto (1–5)</p>
            </div>
            {ctrl.selectedCell && (
              <button
                type="button"
                onClick={() => ctrl.setSelectedCell(null)}
                className="text-xs text-brand underline"
              >
                Limpiar selección
              </button>
            )}
          </div>

          {ctrl.heatmap && (
            <div className="space-y-1.5">
              {likelihoodRows.map((l) => (
                <div key={l} className="grid grid-cols-6 gap-1.5">
                  <div className="flex items-center justify-end pr-2 font-mono text-xs text-ink-muted">
                    P{l}
                  </div>
                  {impactCols.map((im) => {
                    const cell = ctrl.heatmap?.cells.find((c) => c.likelihood === l && c.impact === im);
                    if (!cell) return <div key={im} />;
                    const selected =
                      ctrl.selectedCell?.likelihood === l && ctrl.selectedCell?.impact === im;
                    return (
                      <button
                        key={im}
                        type="button"
                        onClick={() => ctrl.setSelectedCell(cell)}
                        className={`flex h-12 flex-col items-center justify-center rounded border text-xs transition-colors ${
                          selected ? "ring-2 ring-brand" : ""
                        }`}
                        style={{
                          backgroundColor: `${cell.color_hex}1c`,
                          borderColor: `${cell.color_hex}60`,
                          color: "var(--color-text-primary)",
                        }}
                        title={`P${l} × I${im} = ${cell.score} (${cell.level_label})`}
                      >
                        <span className="font-mono text-sm font-semibold tabular-nums">
                          {cell.count > 0 ? cell.count : "·"}
                        </span>
                        <span className="font-mono text-[10px] text-ink-secondary tabular-nums">
                          {cell.score}
                        </span>
                      </button>
                    );
                  })}
                </div>
              ))}
              <div className="grid grid-cols-6 gap-1.5 pt-1">
                <div />
                {impactCols.map((im) => (
                  <div key={im} className="text-center font-mono text-xs text-ink-muted">
                    I{im}
                  </div>
                ))}
              </div>
            </div>
          )}

          {ctrl.selectedCell && (
            <div className="mt-4 rounded border border-line bg-surface-muted p-3 text-xs">
              <div className="font-semibold text-ink">
                Celda P{ctrl.selectedCell.likelihood} × I{ctrl.selectedCell.impact} (Puntaje{" "}
                {ctrl.selectedCell.score} · {ctrl.selectedCell.level_label})
              </div>
              {ctrl.selectedCell.risks.length === 0 ? (
                <p className="mt-1 text-ink-muted">Sin riesgos residuales en esta celda.</p>
              ) : (
                <ul className="mt-1.5 space-y-1">
                  {ctrl.selectedCell.risks.map((rk) => (
                    <li key={rk.id} className="font-mono text-ink-secondary">
                      {rk.code} · {rk.title} ({rk.asset_name})
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </div>

        <div className="rounded-md border border-line bg-surface p-5 lg:col-span-6">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-sm font-semibold text-ink">
              Inventario de Activos ({ctrl.assets.length})
            </h3>
          </div>
          <div className="divide-y divide-line">
            {ctrl.assets.length === 0 ? (
              <p className="py-6 text-center text-xs text-ink-muted">
                Registra tu primer activo tecnológico o de información.
              </p>
            ) : (
              ctrl.assets.map((a) => (
                <div key={a.id} className="flex items-start justify-between gap-3 py-3 text-xs">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-semibold text-ink-muted">{a.code}</span>
                      <span className="font-semibold text-ink">{a.name}</span>
                    </div>
                    <div className="mt-0.5 text-ink-muted">
                      {a.asset_type.name} · {a.hostname_or_ip || a.environment}
                    </div>
                    {a.iso_controls.length > 0 && (
                      <div className="mt-1 flex flex-wrap gap-1">
                        {a.iso_controls.map((c) => (
                          <span
                            key={c}
                            className="rounded border border-line bg-surface-muted px-1.5 py-0.5 font-mono text-[10px] text-ink-secondary"
                          >
                            {c}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                  <StatusBadge label={a.criticality.label} colorHex={a.criticality.color_hex} />
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      <div className="overflow-hidden rounded-md border border-line bg-surface">
        <div className="border-b border-line bg-surface-muted px-4 py-3">
          <h3 className="text-sm font-semibold text-ink">
            Registro de Riesgos ({ctrl.risks.length})
          </h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-line bg-surface-muted text-xs font-semibold uppercase tracking-wider text-ink-muted">
                <th className="px-4 py-2.5">Código / Escenario</th>
                <th className="px-4 py-2.5">Activo</th>
                <th className="px-4 py-2.5">Inherente</th>
                <th className="px-4 py-2.5">Residual</th>
                <th className="px-4 py-2.5">Tratamiento</th>
                <th className="px-4 py-2.5">Controles ISO</th>
                <th className="px-4 py-2.5 text-right">Acción</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {ctrl.risks.map((r) => (
                <tr key={r.id} className="hover:bg-surface-hover">
                  <td className="px-4 py-2.5">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-semibold text-ink-muted">{r.code}</span>
                      <span className="font-medium text-ink">{r.title}</span>
                    </div>
                    <div className="mt-0.5 line-clamp-1 text-xs text-ink-muted">
                      {r.treatment_plan || r.threat_description}
                    </div>
                  </td>
                  <td className="whitespace-nowrap px-4 py-2.5 text-xs text-ink-secondary">{r.asset.name}</td>
                  <td className="whitespace-nowrap px-4 py-2.5">
                    <StatusBadge
                      label={`${r.inherent.level_label} (${r.inherent.score})`}
                      colorHex={r.inherent.color_hex}
                      mono
                    />
                  </td>
                  <td className="whitespace-nowrap px-4 py-2.5">
                    <StatusBadge
                      label={`${r.residual.level_label} (${r.residual.score})`}
                      colorHex={r.residual.color_hex}
                      mono
                    />
                  </td>
                  <td className="whitespace-nowrap px-4 py-2.5 text-xs text-ink-secondary">
                    {r.treatment.label}
                  </td>
                  <td className="px-4 py-2.5">
                    <div className="flex flex-wrap gap-1">
                      {r.iso_controls.map((c) => (
                        <span
                          key={c}
                          className="rounded border border-line bg-surface-muted px-1.5 py-0.5 font-mono text-[11px] text-ink-secondary"
                        >
                          {c}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td className="whitespace-nowrap px-4 py-2.5 text-right">
                    <button
                      type="button"
                      onClick={() => ctrl.handleDeleteRisk(r.id)}
                      className="rounded p-1 text-ink-muted hover:bg-danger-bg hover:text-danger-text"
                      title="Eliminar riesgo"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal
        open={ctrl.assetModalOpen}
        onClose={() => ctrl.setAssetModalOpen(false)}
        title="Registrar Activo de Información"
        subtitle="Clasificado según catálogos SSOT (tipo, criticidad y controles Anexo A)."
      >
        <form onSubmit={submitAsset} className="space-y-3">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Código *</label>
              <input
                required
                value={assetCode}
                onChange={(e) => setAssetCode(e.target.value)}
                placeholder="DB-PROD-01"
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 font-mono text-sm text-ink"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Nombre *</label>
              <input
                required
                value={assetName}
                onChange={(e) => setAssetName(e.target.value)}
                placeholder="Base de Datos PostgreSQL SGSI"
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Tipo de Activo</label>
              <select
                value={assetType}
                onChange={(e) => setAssetType(e.target.value)}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              >
                {catalogs?.asset_types.map((t) => (
                  <option key={t.code} value={t.code}>
                    {t.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Criticidad</label>
              <select
                value={assetCrit}
                onChange={(e) => setAssetCrit(e.target.value)}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              >
                {catalogs?.asset_criticalities.map((c) => (
                  <option key={c.code} value={c.code}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Hostname / IP</label>
              <input
                value={assetHost}
                onChange={(e) => setAssetHost(e.target.value)}
                placeholder="10.0.0.15"
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 font-mono text-sm text-ink"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">
                Controles ISO (separados por coma)
              </label>
              <input
                value={assetControls}
                onChange={(e) => setAssetControls(e.target.value)}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 font-mono text-sm text-ink"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-ink-secondary">Descripción</label>
            <textarea
              rows={2}
              value={assetDesc}
              onChange={(e) => setAssetDesc(e.target.value)}
              className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => ctrl.setAssetModalOpen(false)}
              className="rounded-md border border-line-strong px-3 py-1.5 text-xs font-medium text-ink-secondary"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={ctrl.saving}
              className="rounded-md bg-brand px-4 py-1.5 text-xs font-medium text-brand-text hover:bg-brand-hover"
            >
              {ctrl.saving ? "Guardando..." : "Guardar Activo"}
            </button>
          </div>
        </form>
      </Modal>

      <Modal
        open={ctrl.riskModalOpen}
        onClose={() => ctrl.setRiskModalOpen(false)}
        title="Registrar Escenario de Riesgo (ISO/IEC 27005)"
        subtitle="Puedes solicitar a Groq IA una evaluación sugerida de probabilidad, impacto y controles."
        maxWidthClass="max-w-3xl"
      >
        <form onSubmit={submitRisk} className="space-y-3.5">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Código *</label>
              <input
                required
                value={riskCode}
                onChange={(e) => setRiskCode(e.target.value)}
                placeholder="RSK-009"
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 font-mono text-sm text-ink"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-medium text-ink-secondary">Activo afectado *</label>
              <select
                value={riskAssetId || ctrl.assets[0]?.id || ""}
                onChange={(e) => setRiskAssetId(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              >
                {ctrl.assets.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.code} · {a.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-ink-secondary">Título del riesgo *</label>
            <input
              required
              value={riskTitle}
              onChange={(e) => setRiskTitle(e.target.value)}
              placeholder="Acceso no autorizado por fuerza bruta SSH"
              className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
            />
          </div>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Amenaza *</label>
              <textarea
                required
                rows={2}
                value={threat}
                onChange={(e) => setThreat(e.target.value)}
                placeholder="Ataque automatizado contra credenciales administrativas"
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Vulnerabilidad *</label>
              <textarea
                required
                rows={2}
                value={vuln}
                onChange={(e) => setVuln(e.target.value)}
                placeholder="Ausencia de bloqueo automático y MFA en cuentas privilegiadas"
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              />
            </div>
          </div>

          <div className="flex justify-end">
            <button
              type="button"
              disabled={ctrl.aiLoading || !threat.trim() || !vuln.trim()}
              onClick={triggerAiAssist}
              className="rounded-md border border-line-strong bg-surface-muted px-3 py-1.5 text-xs font-medium text-ink hover:bg-surface-hover disabled:opacity-50"
            >
              {ctrl.aiLoading
                ? "Evaluando con Groq IA..."
                : "Asistir Evaluación con Groq IA (Autocompletar)"}
            </button>
          </div>

          {ctrl.aiDraft && <AiVerdictPanel analysis={ctrl.aiDraft} />}

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Prob. Inherente</label>
              <select
                value={inhL}
                onChange={(e) => setInhL(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-2 py-1.5 text-xs text-ink"
              >
                {catalogs?.likelihood_scales.map((x) => (
                  <option key={x.score} value={x.score}>
                    {x.score} · {x.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Imp. Inherente</label>
              <select
                value={inhI}
                onChange={(e) => setInhI(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-2 py-1.5 text-xs text-ink"
              >
                {catalogs?.impact_scales.map((x) => (
                  <option key={x.score} value={x.score}>
                    {x.score} · {x.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Prob. Residual</label>
              <select
                value={resL}
                onChange={(e) => setResL(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-2 py-1.5 text-xs text-ink"
              >
                {catalogs?.likelihood_scales.map((x) => (
                  <option key={x.score} value={x.score}>
                    {x.score} · {x.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Imp. Residual</label>
              <select
                value={resI}
                onChange={(e) => setResI(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-2 py-1.5 text-xs text-ink"
              >
                {catalogs?.impact_scales.map((x) => (
                  <option key={x.score} value={x.score}>
                    {x.score} · {x.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-medium text-ink-secondary">Estrategia de Tratamiento</label>
              <select
                value={treatment}
                onChange={(e) => setTreatment(e.target.value)}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
              >
                {catalogs?.risk_treatments.map((t) => (
                  <option key={t.code} value={t.code}>
                    {t.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-ink-secondary">
                Controles ISO Mitigadores
              </label>
              <input
                value={riskControls}
                onChange={(e) => setRiskControls(e.target.value)}
                className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 font-mono text-sm text-ink"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-ink-secondary">Plan de Tratamiento</label>
            <textarea
              rows={2}
              value={plan}
              onChange={(e) => setPlan(e.target.value)}
              className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-1.5 text-sm text-ink"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => ctrl.setRiskModalOpen(false)}
              className="rounded-md border border-line-strong px-3 py-1.5 text-xs font-medium text-ink-secondary"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={ctrl.saving}
              className="rounded-md bg-brand px-4 py-1.5 text-xs font-medium text-brand-text hover:bg-brand-hover"
            >
              {ctrl.saving ? "Registrando..." : "Guardar Riesgo"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
