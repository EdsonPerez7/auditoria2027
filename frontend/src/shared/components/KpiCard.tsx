/** Tarjeta KPI minimalista corporativa con tipografia tabular (DESIGN_SYSTEM.md). */

import React from "react";

interface KpiCardProps {
  label: string;
  value: string | number;
  helper?: string;
  accentColor?: string;
}

export const KpiCard: React.FC<KpiCardProps> = ({ label, value, helper, accentColor }) => {
  return (
    <div className="rounded-md border border-slate-200 bg-white p-4">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wider text-slate-500">{label}</span>
        {accentColor && (
          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: accentColor }} />
        )}
      </div>
      <div className="mt-2 font-mono text-2xl font-semibold text-slate-900 tabular-nums">{value}</div>
      {helper && <p className="mt-1 text-xs text-slate-500">{helper}</p>}
    </div>
  );
};

