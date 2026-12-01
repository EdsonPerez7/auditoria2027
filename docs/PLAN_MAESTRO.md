# Plan Maestro de Ingeniería — Plataforma de Auditoría Continua ISO/IEC 27001:2022 + Wazuh + IA

**Proyecto Final de Curso — Grupo 3**
* Perez Rojas Frey Edson
* Vila Valenzuela Gustavo Alejandro
* Sánchez Mirones Mario Eduardo
* Valencia Garriazo Jose Carlos

**Plazo de entrega:** 4 días (Martes → Viernes)
**Infraestructura:** Oracle Cloud (Instancia ARM64 `aarch64`, 2 vCPU, 11 GB RAM / 9.2 GB libres, 52 GB disco libre) + Cloudflare Workers (`*.workers.dev`) + Cloudflare Tunnel (`cloudflared`)
**Motor IA:** Groq API (modelos Llama 3.3 / Mixtral configurables por variable de entorno)
**SIEM / Auditoría Continua:** Wazuh `4.14.9` (imágenes oficiales multi-arquitectura `linux/arm64`)

---

## 1. Principios Arquitectónicos Innegociables

> [!IMPORTANT]
> Estas 5 reglas rigen **todo el repositorio**. Cualquier módulo, endpoint o componente que las incumpla deberá refactorizarse antes de pasar a la siguiente fase.

### 1.1 Regla #1 — Cero Hardcoding (Zero Hardcoding Policy)
1. **Secretos y entorno:** Prohibido escribir API keys (Groq, Wazuh, JWT), contraseñas de BD, IPs, dominios o puertos en el código fuente. Todo entra por variables de entorno (`.env`, excluido en `.gitignore`, documentado en `.env.example`) y se valida al arranque mediante esquemas tipados (`pydantic-settings` en backend y `env.ts` en frontend).
2. **Datos normativos y catálogos:** Los 93 controles ISO/IEC 27001:2022, temas, estados de cumplimiento, niveles de riesgo, colores de matriz, tipos de activos y roles **no se escriben en el código ni en el frontend**. Se definen en los **Archivos de la Verdad (SSOT)**, se cargan a PostgreSQL y el frontend los consume vía API (`/api/v1/catalogs`).
3. **Reglas de negocio e IA:** Las reglas de mapeo Wazuh → ISO 27001, los umbrales de la matriz de riesgos y los prompts de Groq residen en archivos SSOT / tablas de configuración, nunca como strings fijos dentro de servicios o controladores.

### 1.2 Regla #2 — Archivos de la Verdad (Single Source of Truth — SSOT)
Toda la semántica del dominio vive centralizada en el directorio `/ssot/` del monorepo y alimenta automáticamente a la base de datos y validadores:

| Archivo SSOT | Propósito | Consumidores |
| :--- | :--- | :--- |
| `ssot/iso27001_2022_catalog.json` | Los 4 temas (A.5, A.6, A.7, A.8) y los **93 controles del Anexo A** con atributos oficiales. | Seeder PostgreSQL, Motor de Cumplimiento, IA |
| `ssot/risk_methodology.json` | Escalas de Probabilidad (1–5) e Impacto (1–5), niveles de riesgo (min/max, color, SLA), estrategias de tratamiento ISO 27005. | Seeder PostgreSQL, `RiskCalculatorService`, Heatmap UI |
| `ssot/wazuh_iso_mapping.json` | Mapeo declarativo de grupos/reglas/SCA de Wazuh hacia códigos de control ISO 27001:2022 y peso de impacto. | Seeder PostgreSQL, Motor de Auditoría Continua |
| `ssot/ai_prompts.yaml` | Plantillas versionadas de prompts (análisis de alertas, remediación, evaluación de riesgo, informe ejecutivo) y esquema JSON esperado. | `GroqLLMGateway`, Tabla `ai_prompt_templates` |
| `ssot/system_catalogs.json` | Roles RBAC, tipos de activos, criticidades, estados de cumplimiento y estados de alertas. | Seeder PostgreSQL, Controladores, Frontend |

### 1.3 Regla #3 — Clean Architecture + Patrón MVC
Combinamos **Clean Architecture** (dependencias siempre apuntando hacia el Dominio) con **MVC** en la capa de presentación tanto en Backend como en Frontend:

```mermaid
flowchart TB
    subgraph Frontend["Frontend (Next.js/React en Cloudflare Pages)"]
        V["View (Componentes puros UI)"]
        FC["Controller (Custom Hooks / Actions)"]
        FM["Model (Tipos TS + Repositorios HTTP)"]
        V --> FC --> FM
    end

    subgraph Backend["Backend (FastAPI en Oracle Cloud)"]
        subgraph Pres["Presentation Layer (MVC)"]
            BC["Controllers (Routers HTTP)"]
            BV["Views / ViewModels (Schemas & PDF Views)"]
        end
        subgraph App["Application Layer"]
            UC["Use Cases (Interactors & DTOs)"]
        end
        subgraph Dom["Domain Layer (Sin frameworks)"]
            ENT["Entities, Value Objects & Domain Services"]
            PORT["Ports / Interfaces (Repos & Gateways)"]
        end
        subgraph Infra["Infrastructure Layer"]
            DB["PostgreSQL Repositories (SQLAlchemy)"]
            WZ["Wazuh API & Indexer Adapter"]
            GQ["Groq AI Adapter"]
            PDF["PDF Renderer Adapter"]
        end
        BC --> UC --> ENT
        UC --> PORT
        DB -.-> PORT
        WZ -.-> PORT
        GQ -.-> PORT
        PDF -.-> PORT
        BC --> BV
    end

    FM -->|HTTPS vía Cloudflare Tunnel| BC
```

### 1.4 Regla #4 — Modularización y Reutilización
El sistema se divide en módulos autónomos y reutilizables (tanto en backend como en frontend):
* `core`: configuración, logging estructurado, manejo centralizado de excepciones, utilidades HTTP y cliente API genérico.
* `auth`: autenticación JWT, hash seguro de contraseñas y autorización por roles (RBAC).
* `catalogs`: sincronización SSOT → PostgreSQL y provisión dinámica de catálogos a la UI.
* `iso_compliance`: gestión de los 93 controles ISO 27001:2022, evaluaciones, evidencias y cálculo de madurez.
* `wazuh_integration`: cliente desacoplado de Wazuh Manager API e Indexer (OpenSearch), sincronización de agentes/alertas/SCA y motor de mapeo dinámico a ISO.
* `risk_management`: inventario de activos, registro de riesgos, motor de cálculo configurable (Probabilidad × Impacto), matriz de calor y planes de tratamiento.
* `ai_analyst`: integración con Groq API usando plantillas SSOT, persistencia de análisis y caché por huella de evento.
* `reporting`: compilación de métricas y renderizado de informes ejecutivos de auditoría en PDF.

### 1.5 Regla #5 — Base de Datos Relacional Normalizada (3FN / BCNF)
* **1FN:** Todos los atributos son atómicos (sin listas separadas por comas ni blobs de texto para relaciones).
* **2FN:** Todas las columnas no clave dependen de la clave primaria completa (relaciones N:M resueltas con tablas puente explícitas).
* **3FN:** Sin dependencias transitivas; todo valor repetible o clasificatorio (temas ISO, estados, niveles de riesgo, tipos de activo, tratamientos, roles) se extrae a tablas maestras referenciadas por clave foránea (`FK`).

```mermaid
erDiagram
    roles ||--o{ users : "has"
    iso_themes ||--o{ iso_controls : "groups"
    compliance_statuses ||--o{ control_assessments : "classifies"
    iso_controls ||--o{ control_assessments : "evaluated_by"
    users ||--o{ control_assessments : "audits"
    control_assessments ||--o{ control_evidences : "supported_by"

    asset_types ||--o{ assets : "categorizes"
    asset_criticalities ||--o{ assets : "rates"
    users ||--o{ assets : "owns"
    assets ||--o{ asset_controls : "protected_by"
    iso_controls ||--o{ asset_controls : "applies_to"

    assets ||--o{ risks : "exposed_to"
    risk_levels ||--o{ risks : "inherent_level"
    risk_levels ||--o{ risks : "residual_level"
    risk_treatments ||--o{ risks : "treated_with"
    risks ||--o{ risk_control_links : "mitigated_by"
    iso_controls ||--o{ risk_control_links : "mitigates"

    wazuh_agents ||--o{ wazuh_alerts : "generates"
    wazuh_agents ||--o{ wazuh_sca_checks : "reports"
    assets ||--o| wazuh_agents : "monitored_by"
    wazuh_alerts ||--o{ alert_control_mappings : "impacts"
    iso_controls ||--o{ alert_control_mappings : "mapped_from"
    wazuh_mapping_rules ||--o{ alert_control_mappings : "matched_by"

    ai_prompt_templates ||--o{ ai_analyses : "rendered_from"
    users ||--o{ ai_analyses : "requested_by"
    users ||--o{ audit_reports : "generated_by"
```

---

## 2. Arquitectura de Despliegue (Oracle Cloud + Cloudflare)

Para convivir de forma segura con los servicios actuales del servidor Oracle (`rentibot-agent`, `brainglaciares_api`, `okapy_*`), nuestro stack corre completamente aislado en una red Docker dedicada (`auditoria_net`) con puertos libres y límites estrictos de RAM:

| Componente | Ubicación | Puerto Interno / Host | Límite de Memoria |
| :--- | :--- | :--- | :--- |
| **Wazuh Indexer (`4.14.9` ARM64)** | Oracle Cloud (Docker) | `9200` (solo `127.0.0.1` + red Docker) | `2G` (JVM `-Xms1g -Xmx1g`) |
| **Wazuh Manager (`4.14.9` ARM64)** | Oracle Cloud (Docker) | `55000` (API solo `127.0.0.1`), `1514/1515` (Agentes) | `1.5G` |
| **Wazuh Dashboard (`4.14.9` ARM64)** | Oracle Cloud (Docker) | `5601` (solo `127.0.0.1:5601`) | `1G` |
| **Wazuh Agent de Demostración** | Oracle Cloud (Contenedor Ubuntu/Agente) | Conectado por red interna al Manager | `256M` |
| **PostgreSQL 16 (Normalizado 3FN)** | Oracle Cloud (Docker) | `5432` solo red Docker (sin colisión con `okapy_postgres`) | `512M` |
| **Backend API (FastAPI Clean+MVC)** | Oracle Cloud (Docker) | `127.0.0.1:8090` → expuesto vía `cloudflared` | `512M` |
| **Frontend Web (Next.js/React)** | **Cloudflare Pages** (`*.pages.dev`) | HTTPS nativo Cloudflare | Edge / Estático |

> [!NOTE]
> Consumo estimado total del stack completo: **~4.5–5.5 GB de RAM** sobre los **9.2 GB disponibles**, dejando ~4 GB de margen seguro para los otros proyectos del servidor.

---

## 3. Estructura del Monorepo

```text
Auditoria/
├── .gitignore
├── .env.example                        # Plantilla documentada (cero secretos)
├── docs/
│   └── PLAN_MAESTRO.md                 # Espejo documental del plan
├── ssot/                               # ARCHIVOS DE LA VERDAD
│   ├── iso27001_2022_catalog.json      # 4 temas + 93 controles Anexo A
│   ├── risk_methodology.json           # Escalas 1-5, niveles, colores, tratamientos
│   ├── wazuh_iso_mapping.json          # Reglas dinámicas Wazuh -> ISO 27001
│   ├── ai_prompts.yaml                 # Prompts versionados para Groq
│   └── system_catalogs.json            # Roles, tipos de activos, estados
├── infra/
│   ├── wazuh/                          # Stack Wazuh 4.14.9 ARM64 (parametrizado con .env)
│   └── app/                            # docker-compose.yml (PostgreSQL + Backend + Tunnel)
├── backend/                            # Clean Architecture + MVC (FastAPI)
│   ├── alembic/                        # Migraciones SQL versionadas
│   ├── app/
│   │   ├── core/                       # Config (pydantic-settings), security, logging, errors
│   │   ├── domain/                     # Entidades, Value Objects, Servicios de Dominio, Puertos
│   │   ├── application/                # Casos de Uso y DTOs por módulo
│   │   ├── infrastructure/             # ORM/Repositorios, Wazuh Adapter, Groq Adapter, PDF, SSOT Loader
│   │   └── presentation/               # MVC: Controllers (routers), Schemas (ViewModels), Views
│   └── tests/                          # Pruebas unitarias de dominio y pruebas de integración
└── frontend/                           # Clean Architecture + MVC (Next.js/React + Tailwind)
    └── src/
        ├── core/                       # Env config, HTTP client, auth provider, shared types
        ├── shared/                     # Componentes UI reutilizables (KPI, DataTable, Heatmap, Layout)
        └── features/                   # Módulos: auth, dashboard, iso-controls, wazuh, risks, ai-analyst, reports
            └── <feature>/
                ├── model/              # Tipos, mappers y repositorios HTTP
                ├── controller/         # Hooks controladores (estado y lógica de interacción)
                └── view/               # Componentes presentacionales puros
```

---

## 4. Plan Detallado por Fases (4 Días)

### Fase 0 — Infraestructura Base y Despliegue de Wazuh ARM64 (Día 1 — Mañana)
**Objetivo:** Tener Wazuh 4.14.9 corriendo estable en Oracle Cloud con certificados TLS, API operativa y un agente activo generando telemetría real.
1. Crear directorio `/home/ubuntu/auditoria-platform/wazuh` en Oracle Cloud.
2. Descargar configuración oficial de `wazuh/wazuh-docker` (`v4.14.9`) y parametrizar credenciales/puertos en `.env` (sin contraseñas hardcodeadas en `docker-compose.yml`).
3. Aplicar límites de memoria (`-Xms1g -Xmx1g` para Indexer, `mem_limit` en contenedores) y enlazar puertos sensibles solo a `127.0.0.1`.
4. Generar certificados TLS con `wazuh/wazuh-certs-generator:0.0.5` (nativo ARM64).
5. Levantar `wazuh.indexer`, `wazuh.manager` y `wazuh.dashboard`, verificar autenticación JWT contra la API de Wazuh (`:55000`) y consulta de índices en OpenSearch (`:9200`).
6. Desplegar un **Wazuh Agent** de prueba conectado al Manager para capturar eventos reales (SCA de CIS Benchmark, FIM en archivos vigilados y alertas de sistema).

**Criterio de aceptación:** `wazuh.manager`, `wazuh.indexer`, `wazuh.dashboard` en estado `Up (healthy)`, API JWT respondiendo `200 OK` y al menos 1 agente en estado `active`.

---

### Fase 1 — Fundación del Monorepo, Archivos de la Verdad (SSOT) y Base de Datos 3FN (Día 1 — Tarde)
**Objetivo:** Establecer los archivos SSOT, levantar PostgreSQL 16 y ejecutar migraciones + seeders idempotentes.
1. Inicializar estructura del monorepo (`ssot/`, `backend/`, `frontend/`, `infra/`), `.gitignore` estricto y `.env.example`.
2. Construir los 5 archivos SSOT completos (incluyendo los **93 controles oficiales de ISO/IEC 27001:2022** en `iso27001_2022_catalog.json`).
3. Diseñar el esquema normalizado en **3FN** con SQLAlchemy + Alembic (18 tablas con FKs, índices y constraints).
4. Implementar el módulo `SSOTSeeder` idempotente que lee `/ssot/*` y sincroniza tablas maestras sin duplicar registros.
5. Levantar PostgreSQL 16 en Docker y validar integridad referencial y conteo exacto (4 temas, 93 controles, escalas de riesgo, reglas Wazuh, plantillas IA).

**Criterio de aceptación:** Base de datos migrada en 3FN y poblada 100% desde `/ssot/` con un solo comando reproducible.

---

### Fase 2 — Backend Clean Architecture + MVC e Integración Real con Wazuh (Día 2 — Mañana)
**Objetivo:** API REST modular operativa, conectada a PostgreSQL y sincronizando eventos reales desde Wazuh.
1. Implementar `core/` (configuración validada desde `.env`, JWT Auth, RBAC, manejador global de errores y formato `ApiResponse` uniforme).
2. Implementar capa `domain/` pura: Entidades, `RiskCalculatorService` (usa umbrales desde BD/SSOT), `ComplianceScoreService` (calcula % de cumplimiento global y por tema A.5–A.8) e interfaces de puertos.
3. Implementar repositorios PostgreSQL y casos de uso/controladores MVC para:
   * `/api/v1/auth` (login, perfil, roles)
   * `/api/v1/catalogs` (todos los catálogos SSOT para que el frontend no hardcodee nada)
   * `/api/v1/iso-controls` (listado filtrable de 93 controles, evaluación de cumplimiento, registro de evidencias)
   * `/api/v1/assets` y `/api/v1/risks` (CRUD, matriz de riesgos 5×5, cálculo automático de riesgo inherente y residual)
4. Implementar `WazuhApiAdapter` y `WazuhIndexerAdapter` en `infrastructure/`:
   * Sincronización de agentes, alertas recientes y resultados SCA.
   * Motor de mapeo dinámico que lee `wazuh_mapping_rules` de BD, vincula alertas a controles ISO (`alert_control_mappings`) y actualiza indicadores de auditoría continua.

**Criterio de aceptación:** OpenAPI/Swagger completo, tests unitarios de dominio en verde y alertas reales de Wazuh persistidas y mapeadas automáticamente a controles ISO 27001:2022.

---

### Fase 3 — Motor de Inteligencia Artificial (Groq) y Generador de Reportes PDF (Día 2 — Tarde / Día 3 — Mañana)
**Objetivo:** Capacidades reales de IA gobernadas por prompts SSOT y generación de informes ejecutivos descargables.
1. Implementar `GroqLLMGateway` leyendo `GROQ_API_KEY`, `GROQ_MODEL` y parámetros desde `.env` + plantillas desde `ai_prompt_templates` (cargadas de `ssot/ai_prompts.yaml`).
2. Implementar casos de uso de IA con salida JSON estructurada y persistencia en `ai_analyses`:
   * **Análisis de Alerta Wazuh:** explica el incidente en lenguaje técnico y de negocio, identifica brechas ISO 27001:2022 y propone remediación paso a paso.
   * **Asistente de Gestión de Riesgos:** a partir de un activo + amenaza, sugiere Probabilidad, Impacto, controles del Anexo A aplicables y plan de tratamiento.
   * **Resumen Ejecutivo de Auditoría:** sintetiza el estado actual de cumplimiento, top hallazgos de Wazuh y hoja de ruta priorizada.
3. Implementar `PDFReportAdapter` para exportar el **Informe Ejecutivo de Auditoría Continua ISO/IEC 27001:2022** (resumen ejecutivo IA, cumplimiento por dominio, matriz de riesgos, alertas críticas Wazuh y plan de acción).

**Criterio de aceptación:** Endpoints de IA respondiendo en <5s con Groq, análisis persistidos en BD y PDF descargable verificado.

---

### Fase 4 — Frontend Clean + MVC y Despliegue en Cloudflare (Día 3 — Tarde)
**Objetivo:** Aplicación web moderna, limpia, 100% libre de hardcoding, desplegada en Cloudflare Pages y conectada al backend en Oracle vía Cloudflare Tunnel.
1. Configurar proyecto Frontend (Next.js / React + TypeScript + Tailwind CSS) con arquitectura modular (`core/`, `shared/`, `features/<modulo>/{model,controller,view}`).
2. Construir módulos visuales reutilizables consumiendo `/api/v1/catalogs` y APIs de negocio:
   * **Dashboard Ejecutivo:** KPIs de cumplimiento ISO 27001:2022, gráfico por dominios (A.5–A.8), alertas Wazuh por severidad, resumen de riesgos críticos.
   * **Auditoría ISO/IEC 27001:2022:** Explorador de los 93 controles, filtros por tema/estado, actualización de cumplimiento, carga de evidencias y alertas Wazuh vinculadas.
   * **Auditoría Continua (Wazuh):** Estado de agentes, tabla de alertas sincronizadas, chequeos SCA (hardening) y botón **"Analizar con IA (Groq)"** en cada alerta.
   * **Gestión de Activos y Matriz de Riesgos:** Inventario de activos, **Mapa de Calor 5×5 interactivo**, formulario de evaluación asistido por IA y seguimiento de tratamientos.
   * **Centro de Reportes:** Generación con 1 clic y descarga del Informe Ejecutivo PDF.
3. Configurar `cloudflared` en Oracle para exponer el backend API con HTTPS seguro y desplegar el frontend en **Cloudflare Pages** (`*.pages.dev`).

**Criterio de aceptación:** URL pública en Cloudflare Pages funcionando de punta a punta contra Oracle Cloud + Wazuh + Groq.

---

### Fase 5 — Simulación en Vivo, Auditoría de Calidad y Preparación de Demo (Día 4 — Viernes)
**Objetivo:** Demostrar el flujo completo en tiempo real y verificar el cumplimiento estricto de todas las reglas de ingeniería.
1. **Prueba de Cero Hardcoding:** Auditoría estática buscando secretos, URLs, controles ISO o constantes mágicas en el código.
2. **Simulación de Incidentes Reales en Wazuh:**
   * Modificación de archivo crítico vigilado por FIM (impacta `A.8.9` / `A.8.15`).
   * Simulación de intentos de autenticación fallidos (impacta `A.5.15` / `A.8.5`).
   * Verificación en vivo: Wazuh captura → Backend sincroniza y mapea a ISO → Groq explica y propone remediación → Dashboard actualiza KPIs → PDF refleja el hallazgo.
3. **Guion de Sustentación (Grupo 3):** Distribución clara de la presentación entre los 4 integrantes (Arquitectura/Infra, Wazuh/Auditoría Continua, ISO 27001/Riesgos, IA/Demo en vivo).
