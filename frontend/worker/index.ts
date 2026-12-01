/**
 * Cloudflare Worker Gateway:
 * - Proxy transparente de /api/* y /health hacia env.BACKEND_ORIGIN (cero hardcoding).
 * - Entrega de activos estaticos SPA (React + Vite) desde env.ASSETS.
 */

interface Env {
  ASSETS: { fetch(request: Request): Promise<Response> };
  BACKEND_ORIGIN: string;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    if (url.pathname.startsWith("/api/") || url.pathname === "/health") {
      if (!env.BACKEND_ORIGIN) {
        return new Response(
          JSON.stringify({
            success: false,
            error: {
              code: "MISCONFIGURED_BACKEND_ORIGIN",
              message: "Variable BACKEND_ORIGIN no configurada en el Worker.",
            },
          }),
          { status: 500, headers: { "Content-Type": "application/json" } }
        );
      }

      const origin = env.BACKEND_ORIGIN.replace(/\/+$/, "");
      const targetUrl = `${origin}${url.pathname}${url.search}`;

      const headers = new Headers();
      for (const name of ["authorization", "content-type", "accept"]) {
        const val = request.headers.get(name);
        if (val) headers.set(name, val);
      }
      headers.set("user-agent", "Auditoria-SGSI-Worker/1.0");

      const init: RequestInit = {
        method: request.method,
        headers,
        redirect: "manual",
      };
      if (request.method !== "GET" && request.method !== "HEAD") {
        init.body = request.body;
      }

      try {
        const upstream = await fetch(targetUrl, init);
        const respHeaders = new Headers(upstream.headers);
        respHeaders.set("X-Proxy-Gateway", "cloudflare-worker");
        return new Response(upstream.body, {
          status: upstream.status,
          statusText: upstream.statusText,
          headers: respHeaders,
        });
      } catch (err) {
        console.error(JSON.stringify({ event: "upstream_error", path: url.pathname, error: String(err) }));
        return new Response(
          JSON.stringify({
            success: false,
            error: {
              code: "BACKEND_UNREACHABLE",
              message: "No se pudo conectar con el servidor de auditoria en Oracle Cloud.",
            },
          }),
          { status: 502, headers: { "Content-Type": "application/json" } }
        );
      }
    }

    return env.ASSETS.fetch(request);
  },
};
