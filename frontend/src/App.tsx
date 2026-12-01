/** Raiz de la aplicacion: enrutamiento MVC por modulo y guarda de autenticacion. */

import React, { useState } from "react";
import { AppProvider, useAppContext } from "./core/context/AppContext";
import type { NavSection } from "./core/types/domain";
import { LoginView } from "./features/auth/view/LoginView";
import { DashboardView } from "./features/dashboard/view/DashboardView";
import { IsoControlsView } from "./features/iso-controls/view/IsoControlsView";
import { ReportsView } from "./features/reports/view/ReportsView";
import { RisksView } from "./features/risks/view/RisksView";
import { WazuhView } from "./features/wazuh/view/WazuhView";
import { AppShell } from "./shared/components/AppShell";

const AuthenticatedApp: React.FC = () => {
  const { user, initializing, logout } = useAppContext();
  const [section, setSection] = useState<NavSection>("dashboard");

  if (initializing) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-xs text-slate-500">
        Verificando sesión SGSI...
      </div>
    );
  }

  if (!user) {
    return <LoginView />;
  }

  return (
    <AppShell activeSection={section} onSelectSection={setSection} user={user} onLogout={logout}>
      {section === "dashboard" && <DashboardView onNavigate={setSection} />}
      {section === "iso" && <IsoControlsView />}
      {section === "wazuh" && <WazuhView />}
      {section === "risks" && <RisksView />}
      {section === "reports" && <ReportsView />}
    </AppShell>
  );
};

export const App: React.FC = () => (
  <AppProvider>
    <AuthenticatedApp />
  </AppProvider>
);

export default App;

