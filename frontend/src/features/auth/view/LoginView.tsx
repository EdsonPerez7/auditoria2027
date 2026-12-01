/** Vista MVC de Inicio de Sesion: minimalista corporativa sin gradientes ni glassmorphism. */

import React from "react";
import { ShieldCheck } from "lucide-react";
import { appConfig } from "../../../core/config/env";
import { useAuthController } from "../controller/useAuthController";

export const LoginView: React.FC = () => {
  const { email, setEmail, password, setPassword, loading, error, handleSubmit } = useAuthController();

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-sm rounded-md border border-slate-200 bg-white p-7">
        <div className="mb-6 border-b border-slate-200 pb-4">
          <div className="flex items-center gap-2 text-slate-900">
            <ShieldCheck className="h-5 w-5 text-slate-800" />
            <span className="font-mono text-xs font-semibold uppercase tracking-wider text-slate-600">
              ISO/IEC 27001:2022
            </span>
          </div>
          <h1 className="mt-2 text-lg font-semibold text-slate-900">{appConfig.appTitle}</h1>
          <p className="mt-1 text-xs text-slate-500">
            Acceso institucional al Sistema de Gestión de Seguridad de la Información · {appConfig.organization}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="email" className="block text-xs font-medium text-slate-700">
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
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-slate-900 focus:outline-none"
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-xs font-medium text-slate-700">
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
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-slate-900 focus:outline-none"
            />
          </div>

          {error && (
            <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
          >
            {loading ? "Verificando credenciales..." : "Ingresar al SGSI"}
          </button>
        </form>
      </div>
    </div>
  );
};

