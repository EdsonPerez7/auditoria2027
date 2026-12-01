/** Cliente HTTP reutilizable y tipado con manejo centralizado de JWT y errores. */

import { appConfig } from "../config/env";
import type { ApiEnvelope } from "../types/domain";

export class ApiClientError extends Error {
  status: number;
  code: string;

  constructor(message: string, status: number, code = "API_ERROR") {
    super(message);
    this.status = status;
    this.code = code;
  }
}

class HttpApiClient {
  private onUnauthorized?: () => void;

  setUnauthorizedHandler(handler: () => void) {
    this.onUnauthorized = handler;
  }

  getToken(): string | null {
    return localStorage.getItem(appConfig.tokenStorageKey);
  }

  setToken(token: string | null) {
    if (token) {
      localStorage.setItem(appConfig.tokenStorageKey, token);
    } else {
      localStorage.removeItem(appConfig.tokenStorageKey);
    }
  }

  private buildHeaders(extra?: Record<string, string>): Headers {
    const headers = new Headers({ "Content-Type": "application/json", ...extra });
    const token = this.getToken();
    if (token) {
      headers.set("Authorization", `Bearer ${token}`);
    }
    return headers;
  }

  async request<T>(
    path: string,
    options: { method?: string; body?: unknown; query?: Record<string, string | number | boolean | undefined> } = {}
  ): Promise<T> {
    const url = new URL(`${appConfig.apiBaseUrl}${path}`, window.location.origin);
    if (options.query) {
      Object.entries(options.query).forEach(([k, v]) => {
        if (v !== undefined && v !== null && v !== "") {
          url.searchParams.set(k, String(v));
        }
      });
    }

    const res = await fetch(url.toString(), {
      method: options.method || "GET",
      headers: this.buildHeaders(),
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
    });

    if (res.status === 401) {
      this.setToken(null);
      this.onUnauthorized?.();
    }

    const json = (await res.json().catch(() => null)) as ApiEnvelope<T> | null;
    if (!res.ok || !json || !json.success) {
      const msg =
        json?.error?.message ||
        (json as unknown as { detail?: string })?.detail ||
        `Error de red (${res.status})`;
      throw new ApiClientError(
        typeof msg === "string" ? msg : JSON.stringify(msg),
        res.status,
        json?.error?.code || "HTTP_ERROR"
      );
    }
    return json.data;
  }

  async downloadBlob(path: string, body: unknown, fallbackFilename: string): Promise<void> {
    const res = await fetch(`${appConfig.apiBaseUrl}${path}`, {
      method: "POST",
      headers: this.buildHeaders(),
      body: JSON.stringify(body),
    });

    if (res.status === 401) {
      this.setToken(null);
      this.onUnauthorized?.();
    }

    if (!res.ok) {
      throw new ApiClientError(`Error generando documento PDF (${res.status})`, res.status);
    }

    const blob = await res.blob();
    const disposition = res.headers.get("Content-Disposition") || "";
    const match = disposition.match(/filename="([^"]+)"/);
    const filename = match ? match[1] : fallbackFilename;

    const blobUrl = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = blobUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(blobUrl);
  }
}

export const apiClient = new HttpApiClient();

