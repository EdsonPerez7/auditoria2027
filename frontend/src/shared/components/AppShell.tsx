/** Layout principal minimalista: sidebar institucional oscuro fijo + lienzo claro con scroll independiente. */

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
    <div className="flex h-screen overflow-hidden bg-canvas text-ink">
      <aside className="flex h-screen w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar-bg text-sidebar-text">
        <div className="border-b border-sidebar-border px-5 py-4">
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-brand" />
            <span className="font-mono text-[11px] font-semibold uppercase tracking-wider text-sidebar-muted">
              ISO/IEC 27001:2022
            </span>
          </div>
          <div className="mt-1 text-sm font-semibold text-sidebar-bright">
            Auditoría Continua
          </div>
          <div className="mt-0.5 text-xs text-sidebar-muted">{appConfig.organization}</div>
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
                className={`flex w-full items-center gap-2.5 rounded-md border-l-2 px-3 py-2 text-left text-sm font-medium transition-colors ${
                  active
                    ? "border-brand bg-sidebar-active text-sidebar-bright"
                    : "border-transparent text-sidebar-text hover:bg-sidebar-hover hover:text-sidebar-bright"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="shrink-0 border-t border-sidebar-border bg-sidebar-bg p-3">
          <div className="px-2 py-1.5">
            <div className="truncate text-xs font-semibold text-sidebar-bright">{user.full_name}</div>
            <div className="truncate font-mono text-[11px] text-sidebar-muted">{user.role_name}</div>
          </div>
          <button
            type="button"
            onClick={onLogout}
            className="mt-1.5 flex w-full items-center gap-2 rounded-md border border-sidebar-border px-3 py-1.5 text-xs font-medium text-sidebar-text hover:bg-sidebar-hover hover:text-sidebar-bright"
          >
            <LogOut className="h-3.5 w-3.5" />
            Cerrar sesión
          </button>
        </div>
      </aside>

      <div className="flex h-screen min-w-0 flex-1 flex-col overflow-hidden">
        <header className="flex h-14 shrink-0 items-center justify-between border-b border-line bg-surface px-6">
          <div className="flex items-center gap-3">
            <h1 className="text-sm font-semibold text-ink">{currentNav?.label}</h1>
            <span className="text-line-strong">/</span>
            <span className="font-mono text-xs text-ink-muted">{appConfig.appTitle}</span>
          </div>
          <div className="rounded border border-line bg-surface-muted px-2.5 py-1 font-mono text-xs text-ink-secondary">
            {user.email}
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-6">
          <div className="mx-auto max-w-7xl">{children}</div>
        </main>
      </div>
    </div>
  );
};
