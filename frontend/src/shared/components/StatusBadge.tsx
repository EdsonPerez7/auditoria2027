/** Badge reutilizable sin colores hardcodeados: toma color_hex directo del catalogo SSOT. */

import React from "react";

interface StatusBadgeProps {
  label: string;
  colorHex?: string;
  mono?: boolean;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ label, colorHex = "#475569", mono = false }) => {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 text-xs font-medium ${
        mono ? "font-mono tabular-nums" : ""
      }`}
      style={{
        borderColor: `${colorHex}40`,
        backgroundColor: `${colorHex}12`,
        color: colorHex,
      }}
    >
      <span className="h-1.5 w-1.5 rounded-full shrink-0" style={{ backgroundColor: colorHex }} />
      {label}
    </span>
  );
};

