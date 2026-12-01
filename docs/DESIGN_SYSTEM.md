# Regla General de Diseño UI/UX — Estética Minimalista de Auditoría (Anti-AI Slop)

Este documento establece las reglas obligatorias de interfaz para el frontend de la **Plataforma de Auditoría Continua ISO/IEC 27001:2022**.

## 1. Filosofía Visual
La aplicación es una herramienta técnica de **Auditoría, GRC y Cumplimiento Normativo**, inspirada en estándares sobrios y orientados a datos (referencias: Stripe Dashboard, Linear, GitHub Primer, Vanta/Drata). Debe transmitir rigor, claridad y trazabilidad — **nunca** la estética genérica de prototipo generado por IA.

## 2. Prohibiciones Estrictas (Regla Anti-"Muy IA")
* **Cero Glassmorphism:** Prohibido usar `backdrop-blur`, paneles semitransparentes, brillos de borde o capas flotantes translúcidas.
* **Cero Gradientes Neón / Decorativos:** Prohibido usar fondos oscuros con resplandores morados/azules/cian, textos con `bg-clip-text` degradado o tarjetas con `shadow-purple-*` / `glow`.
* **Cero Adornos Innecesarios:** Prohibido usar emojis en títulos/botones, ilustraciones decorativas, animaciones llamativas (`animate-bounce`, `animate-pulse` estético) o textos promocionales inflados sobre IA.
* **Cero Colores de Estado Hardcodeados:** Los colores de cumplimiento ISO, niveles de riesgo y severidades Wazuh deben provenir exclusivamente del catálogo del backend (`/api/v1/catalogs`).

## 3. Estándar Obligatorio
* **Modo Claro Institucional (Light Mode):**
  * Lienzo base: `#F8FAFC` (gris pizarra muy suave).
  * Superficies/Tarjetas/Tablas: `#FFFFFF` sólido con borde fino de `1px solid #E2E8F0` y esquinas sobrias (`rounded-md` / `6px–8px`), sin sombras pesadas.
* **Paleta Sobria:**
  * Texto primario `#0F172A`, secundario `#475569`, metadatos `#64748B`.
  * Acento primario único: `#1E293B` (carbón) o `#1D4ED8` (azul corporativo sobrio) solo para acciones principales y estado activo de navegación.
  * Colores semánticos (verde, ámbar, naranja, rojo) únicamente en badges pequeños, indicadores de celda de la matriz 5×5 y barras de métricas reales.
* **Tipografía Técnica:**
  * Sans-serif limpia (`Inter`, sistema) para interfaz.
  * Monoespaciada (`JetBrains Mono` / `ui-monospace`) con `tabular-nums` para códigos ISO (`A.8.15`), reglas Wazuh, puntajes, porcentajes, IPs y fechas UTC.
* **Presentación de Análisis IA:**
  * Los resultados de Groq se muestran como **dictámenes técnicos estructurados** (secciones con borde izquierdo discreto, listas numeradas de remediación y evidencias requeridas), nunca como burbujas de chat coloridas ni con chispas decorativas.

