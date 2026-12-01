/** Layout principal minimalista: barra lateral fija blanca + cabecera compacta de auditoria. */

import React from "react";
import {
  Activity,
  FileText,
  LayoutDashboard,
  LogOut,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { appConfig } from "../../core/config/env";
import type { NavSection, UserProfile } from "../../core/types/domain";

interface AppShellProps {
  activeSection: NavSection;
  onSelectSection: (section: NavSection) => void;
  user: UserProfile;
  onLogout: () => void;
  children: React.ReactNode;
}

const NAV_ITEMS: Array<{ id: NavSection; label: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: "dashboard", label: "Panel Ejecutivo", icon: LayoutDashboard },
  { id: "iso", label: "Controles ISO 27001", icon: ShieldCheck },
  { id: "wazuh", label: "Auditoría Wazuh", icon: Activity },
  { id: "risks", label: "Activos y Riesgos", icon: ShieldAlert },
  { id: "reports", label: "Informes PDF", icon: FileText },
];

export const AppShell: React.FC<AppShellProps> = ({
  activeSection,
  onSelectSection,
  user,
  onLogout,
  children,
}) => {
  const currentNav = NAV_ITEMS.find((n) => n.id === activeSection);

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 text-slate-900">
      <aside className="flex h-screen w-60 shrink-0 flex-col border-r border-slate-200 bg-white">
        <div className="border-b border-slate-200 px-5 py-4">
          <div className="font-mono text-xs font-semibold uppercase tracking-wider text-slate-500">
            ISO/IEC 27001:2022
          </div>
          <div className="mt-0.5 text-sm font-semibold text-slate-900">
            Auditoría Continua
          </div>
          <div className="mt-0.5 text-xs text-slate-500">{appConfig.organization}</div>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto p-3">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = item.id === activeSection;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectSection(item.id)}
                className={`flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-left text-sm font-medium transition-colors ${
                  active
                    ? "bg-slate-900 text-white"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="shrink-0 border-t border-slate-200 bg-white p-3">
          <div className="px-2 py-1.5">
            <div className="truncate text-xs font-semibold text-slate-900">{user.full_name}</div>
            <div className="truncate font-mono text-[11px] text-slate-500">{user.role_name}</div>
          </div>
          <button
            type="button"
            onClick={onLogout}
            className="mt-1 flex w-full items-center gap-2 rounded-md border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <LogOut className="h-3.5 w-3.5" />
            Cerrar sesión
          </button>
        </div>
      </aside>

      <div className="flex h-screen min-w-0 flex-1 flex-col overflow-hidden">
        <header className="flex h-14 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-6">
          <div className="flex items-center gap-3">
            <h1 className="text-sm font-semibold text-slate-900">{currentNav?.label}</h1>
            <span className="text-slate-300">/</span>
            <span className="font-mono text-xs text-slate-500">{appConfig.appTitle}</span>
          </div>
          <div className="font-mono text-xs text-slate-500">{user.email}</div>
        </header>

        <main className="flex-1 overflow-y-auto p-6">
          <div className="mx-auto max-w-7xl">{children}</div>
        </main>
      </div>
    </div>
  );
};

