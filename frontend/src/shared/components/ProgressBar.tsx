/** Barra de progreso plana minimalista de 6px usando tokens CSS globales. */

import React from "react";

interface ProgressBarProps {
  value: number;
  colorHex?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({ value, colorHex }) => {
  const clamped = Math.max(0, Math.min(100, value));
  return (
    <div className="h-1.5 w-full overflow-hidden rounded-sm bg-line">
      <div
        className="h-full transition-all duration-200"
        style={{ width: `${clamped}%`, backgroundColor: colorHex || "var(--color-brand)" }}
      />
    </div>
  );
};
