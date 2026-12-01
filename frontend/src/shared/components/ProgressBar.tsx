/** Barra de progreso plana minimalista de 6px sin gradientes ni animaciones decorativas. */

import React from "react";

interface ProgressBarProps {
  value: number;
  colorHex?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({ value, colorHex = "#1E293B" }) => {
  const clamped = Math.max(0, Math.min(100, value));
  return (
    <div className="h-1.5 w-full overflow-hidden rounded-sm bg-slate-200">
      <div
        className="h-full transition-all duration-200"
        style={{ width: `${clamped}%`, backgroundColor: colorHex }}
      />
    </div>
  );
};

