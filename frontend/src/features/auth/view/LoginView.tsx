/** Vista MVC de Inicio de Sesion: minimalista corporativa usando tokens CSS globales. */

import React from "react";
import { ShieldCheck } from "lucide-react";
import { appConfig } from "../../../core/config/env";
import { useAuthController } from "../controller/useAuthController";

export const LoginView: React.FC = () => {
  const { email, setEmail, password, setPassword, loading, error, handleSubmit } = useAuthController();

  return (
    <div className="flex min-h-screen items-center justify-center bg-canvas px-4">
      <div className="w-full max-w-sm overflow-hidden rounded-md border border-line-strong bg-surface">
        <div className="border-b border-sidebar-border bg-sidebar-bg px-6 py-5 text-sidebar-bright">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-brand" />
            <span className="font-mono text-xs font-semibold uppercase tracking-wider text-sidebar-muted">
              ISO/IEC 27001:2022
            </span>
          </div>
          <h1 className="mt-2 text-base font-semibold text-sidebar-bright">{appConfig.appTitle}</h1>
          <p className="mt-1 text-xs text-sidebar-muted">
            Acceso institucional al SGSI · {appConfig.organization}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 p-6">
          <div>
            <label htmlFor="email" className="block text-xs font-medium text-ink-secondary">
              Correo institucional
            </label>
            <input
              id="email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="auditor@organizacion.com"
              className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-2 text-sm text-ink placeholder:text-ink-muted focus:border-brand focus:outline-none"
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-xs font-medium text-ink-secondary">
              Contraseña
            </label>
            <input
              id="password"
              type="password"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              className="mt-1 w-full rounded-md border border-line-strong bg-surface px-3 py-2 text-sm text-ink placeholder:text-ink-muted focus:border-brand focus:outline-none"
            />
          </div>

          {error && (
            <div className="rounded-md border border-danger-border bg-danger-bg px-3 py-2 text-xs text-danger-text">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-md bg-brand px-4 py-2 text-sm font-medium text-brand-text hover:bg-brand-hover disabled:opacity-50"
          >
            {loading ? "Verificando credenciales..." : "Ingresar al SGSI"}
          </button>
        </form>
      </div>
    </div>
  );
};
