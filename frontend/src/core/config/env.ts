/** Configuracion centralizada desde variables de entorno Vite (Zero Hardcoding). */

export const appConfig = {
  apiBaseUrl: (import.meta.env.VITE_API_BASE_URL || "/api/v1").replace(/\/+$/, ""),
  appTitle: import.meta.env.VITE_APP_TITLE || "SGSI · Auditoría Continua ISO/IEC 27001:2022",
  organization: import.meta.env.VITE_APP_ORGANIZATION || "Grupo 3",
  tokenStorageKey: "sgsi_audit_access_token",
} as const;

