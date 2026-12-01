# Archivos de la Verdad (Single Source of Truth — SSOT)

Este directorio contiene **todas las definiciones normativas, metodologicas, catalogos del sistema, reglas de mapeo Wazuh y plantillas de prompts de IA**.

## Regla de Oro (Zero Hardcoding)
Ningun archivo de codigo en `/backend` ni en `/frontend` puede contener valores fijos para:
- Controles o temas de ISO/IEC 27001:2022 (`iso27001_2022_catalog.json`).
- Escalas, umbrales, colores o tratamientos de riesgos (`risk_methodology.json`).
- Reglas de correlacion entre grupos de alertas Wazuh y controles ISO (`wazuh_iso_mapping.json`).
- Plantillas de prompts del motor de Inteligencia Artificial Groq (`ai_prompts.yaml`).
- Roles, estados de cumplimiento, tipos de activos o criticidades (`system_catalogs.json`).

## Flujo de Sincronizacion
```text
/ssot/*.json, *.yaml  --->  SSOTSeeder (Backend)  --->  PostgreSQL (3FN)  --->  /api/v1/catalogs  --->  Frontend (Cloudflare Pages)
```
Cualquier cambio en estos archivos se refleja en todo el sistema ejecutando el seeder idempotente, sin modificar codigo fuente.

