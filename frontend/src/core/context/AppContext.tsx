/** Contexto global de autenticacion y catalogos SSOT dinamicos desde backend. */

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiClient } from "../http/apiClient";
import type { LoginPayload, SystemCatalogs, UserProfile } from "../types/domain";

interface AppContextValue {
  user: UserProfile | null;
  catalogs: SystemCatalogs | null;
  initializing: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  refreshCatalogs: () => Promise<void>;
}

const AppContext = createContext<AppContextValue | undefined>(undefined);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [catalogs, setCatalogs] = useState<SystemCatalogs | null>(null);
  const [initializing, setInitializing] = useState(true);

  const logout = useCallback(() => {
    apiClient.setToken(null);
    setUser(null);
    setCatalogs(null);
  }, []);

  const refreshCatalogs = useCallback(async () => {
    const data = await apiClient.request<SystemCatalogs>("/catalogs");
    setCatalogs(data);
  }, []);

  useEffect(() => {
    apiClient.setUnauthorizedHandler(logout);
    const bootstrap = async () => {
      if (!apiClient.getToken()) {
        setInitializing(false);
        return;
      }
      try {
        const [me, cats] = await Promise.all([
          apiClient.request<UserProfile>("/auth/me"),
          apiClient.request<SystemCatalogs>("/catalogs"),
        ]);
        setUser(me);
        setCatalogs(cats);
      } catch {
        logout();
      } finally {
        setInitializing(false);
      }
    };
    void bootstrap();
  }, [logout]);

  const login = useCallback(async (email: string, password: string) => {
    const res = await apiClient.request<LoginPayload>("/auth/login", {
      method: "POST",
      body: { email, password },
    });
    apiClient.setToken(res.access_token);
    setUser(res.user);
    const cats = await apiClient.request<SystemCatalogs>("/catalogs");
    setCatalogs(cats);
  }, []);

  return (
    <AppContext.Provider value={{ user, catalogs, initializing, login, logout, refreshCatalogs }}>
      {children}
    </AppContext.Provider>
  );
};

export function useAppContext(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useAppContext debe usarse dentro de AppProvider.");
  return ctx;
}

