/** Badge reutilizable sin colores hardcodeados: toma color_hex directo del catalogo SSOT o token global. */

import React from "react";

interface StatusBadgeProps {
  label: string;
  colorHex?: string;
  mono?: boolean;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ label, colorHex, mono = false }) => {
  const isHex = Boolean(colorHex && colorHex.startsWith("#"));
  const resolved = colorHex || "var(--color-text-secondary)";

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 text-xs font-medium ${
        mono ? "font-mono tabular-nums" : ""
      }`}
      style={{
        borderColor: isHex ? `${colorHex}45` : "var(--color-border-strong)",
        backgroundColor: isHex ? `${colorHex}14` : "var(--color-surface-muted)",
        color: resolved,
      }}
    >
      <span className="h-1.5 w-1.5 shrink-0 rounded-full" style={{ backgroundColor: resolved }} />
      {label}
    </span>
  );
};
