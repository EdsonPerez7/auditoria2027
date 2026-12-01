/** Tarjeta KPI minimalista corporativa con tokens globales y tipografia tabular. */

import React from "react";

interface KpiCardProps {
  label: string;
  value: string | number;
  helper?: string;
  accentColor?: string;
}

export const KpiCard: React.FC<KpiCardProps> = ({ label, value, helper, accentColor }) => {
  return (
    <div
      className="rounded-md border border-line bg-surface p-4 border-t-2"
      style={{ borderTopColor: accentColor || "var(--color-brand)" }}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-ink-muted">{label}</span>
        {accentColor && (
          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: accentColor }} />
        )}
      </div>
      <div className="mt-2 font-mono text-2xl font-semibold text-ink tabular-nums">{value}</div>
      {helper && <p className="mt-1 text-xs text-ink-secondary">{helper}</p>}
    </div>
  );
};
