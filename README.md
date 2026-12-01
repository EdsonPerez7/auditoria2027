# Plataforma Web de Auditoría Continua y Gestión de Riesgos ISO/IEC 27001:2022

**Proyecto Final de Curso — Grupo 3 (UNMSM)**
* Perez Rojas Frey Edson
* Vila Valenzuela Gustavo Alejandro
* Sánchez Mirones Mario Eduardo
* Valencia Garriazo Jose Carlos

**URL de Producción (Cloudflare Workers):** https://auditoria-iso27001.unmsm.workers.dev

---

## Arquitectura del Sistema

```text
Usuario (Navegador)
   │ HTTPS
   ▼
Cloudflare Workers (auditoria-iso27001.unmsm.workers.dev)
   ├── /*        → Workers Static Assets (React + Vite + TypeScript · Clean + MVC)
   └── /api/*    → Reverse Proxy Worker (env.BACKEND_ORIGIN)
                        │ HTTPS (Cloudflare Tunnel aislado)
                        ▼
               Oracle Cloud ARM64 (Red Docker auditoria_net)
                ├── Backend FastAPI (Clean Architecture + MVC)
                │     ├── PostgreSQL 16 (28 tablas · Normalización 3FN)
                │     ├── Wazuh 4.14.9 (Manager API + Indexer + SCA)
                │     ├── Groq API (Dictámenes JSON con prompts SSOT)
                │     └── ReportLab (Informes Ejecutivos PDF)
```

---

## Principios de Ingeniería Implementados

1. **Cero Hardcoding:** Toda configuración, credenciales, puertos, modelo LLM (`GROQ_MODEL`) y URLs se inyectan vía `.env` validado por `pydantic-settings` y `import.meta.env`. Catálogos, escalas, colores, reglas Wazuh y prompts provienen de `/ssot/`.
2. **Archivos de la Verdad (`/ssot/`):**
   * `ssot/iso27001_2022_catalog.json` — 4 temas y **93 controles oficiales** del Anexo A.
   * `ssot/risk_methodology.json` — Metodología ISO/IEC 27005 (escalas 1–5, niveles, colores, SLA y tratamientos).
   * `ssot/wazuh_iso_mapping.json` — 14 reglas declarativas de correlación Wazuh → ISO 27001:2022.
   * `ssot/ai_prompts.yaml` — 4 plantillas versionadas de prompts JSON para Groq.
   * `ssot/system_catalogs.json` — Roles RBAC, estados de cumplimiento, tipos/criticidad de activos y severidades.
3. **Clean Architecture + MVC:**
   * Backend: `domain/` (puro, sin imports de frameworks) → `application/` (casos de uso) → `infrastructure/` (repositorios 3FN, gateways Wazuh/Groq/PDF) → `presentation/` (Controladores, ViewModels y Vistas JSON uniformes).
   * Frontend: `core/` + `shared/` + `features/<módulo>/{model,controller,view}`.
4. **Base de Datos Normalizada en 3FN:** 28 tablas relacionales con claves foráneas, tablas puente explícitas (`alert_control_mappings`, `risk_control_links`, `asset_controls`, `wazuh_mapping_rule_controls`, `wazuh_alert_groups`) y migraciones Alembic.
5. **Estética Minimalista de Auditoría:** Definida en `docs/DESIGN_SYSTEM.md` (modo claro institucional, tipografía tabular/monoespaciada, cero glassmorphism, cero gradientes neón).

---

## Pruebas Automatizadas

```bash
# Backend: Dominio puro, integridad SSOT (93 controles), guarda Clean Architecture y Cero Hardcoding
docker exec -e PYTHONPATH=/app auditoria_backend pytest -v /app/tests/test_domain_and_ssot.py
```

## Guía Rápida para la Demo en Vivo (Viernes)

1. Iniciar sesión en https://auditoria-iso27001.unmsm.workers.dev.
2. En **Panel Ejecutivo**, revisar KPIs de cumplimiento ISO 27001:2022, score CIS Benchmark SCA de Wazuh (`52%`) y riesgos residuales.
3. En **Controles ISO 27001**, filtrar por dominio (`A.5`–`A.8`), abrir un control (ej. `A.8.9`), actualizar estado, agregar una evidencia y pulsar **"Generar Plan de Implementación (IA)"**.
4. En **Auditoría Wazuh**, pulsar **"Sincronizar Agentes, SCA y Alertas"** para ingerir eventos reales de Wazuh 4.14.9, mostrar el mapeo automático hacia controles ISO y abrir **"Dictamen IA"** en una alerta.
5. En **Activos y Riesgos**, mostrar la **Matriz de Calor 5×5 interactiva** y registrar un riesgo usando **"Asistir Evaluación con Groq IA (Autocompletar)"**.
6. En **Informes PDF**, emitir y descargar el **Informe Ejecutivo de Auditoría Continua ISO/IEC 27001:2022** con resumen ejecutivo generado por Groq IA.

