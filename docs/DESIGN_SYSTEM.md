# Regla General de Diseño UI/UX — Estética Minimalista de Auditoría (Anti-AI Slop)

Este documento establece las reglas obligatorias de interfaz para el frontend de la **Plataforma de Auditoría Continua ISO/IEC 27001:2022**.

## 1. Filosofía Visual
La aplicación es una herramienta técnica de **Auditoría, GRC y Cumplimiento Normativo**, inspirada en estándares sobrios y orientados a datos (referencias: Stripe Dashboard, Linear, GitHub Primer, Vanta/Drata). Debe transmitir rigor, claridad y trazabilidad — **nunca** la estética genérica de prototipo generado por IA.

## 2. Prohibiciones Estrictas (Regla Anti-"Muy IA" y Cero Hardcoding UI)
* **Cero Glassmorphism:** Prohibido usar `backdrop-blur`, paneles semitransparentes, brillos de borde o capas flotantes translúcidas.
* **Cero Gradientes Neón / Decorativos:** Prohibido usar fondos con resplandores morados/azules/cian, textos degradados o tarjetas con `glow`.
* **Cero Adornos Innecesarios:** Prohibido usar emojis en títulos/botones, ilustraciones decorativas o animaciones llamativas.
* **Cero Colores Hardcodeados en Componentes:**
  * Los colores de datos (cumplimiento ISO, matriz 5×5, severidades Wazuh) provienen exclusivamente de `/api/v1/catalogs` (SSOT).
  * Los colores del tema UI provienen exclusivamente del **Archivo de la Verdad de Tema** `frontend/src/core/theme/tokens.css` expuesto como clases semánticas en `frontend/tailwind.config.js` (`bg-canvas`, `bg-surface`, `bg-sidebar-bg`, `bg-brand`, `text-ink`, `border-line`, etc.).

## 3. Paleta Institucional Global (`frontend/src/core/theme/tokens.css`)
* **Sidebar institucional oscuro:** `--color-sidebar-bg: #0f172a` con borde activo `--color-brand: #1d4ed8`.
* **Lienzo principal:** `--color-canvas: #f1f5f9` (gris pizarra frío para dar contraste nítido a las superficies).
* **Superficies/Tarjetas/Tablas:** `--color-surface: #ffffff` sólido con borde `--color-border: #e2e8f0`.
* **Acento corporativo:** `--color-brand: #1d4ed8` (hover `#1e40af`) para botones primarios, gráficos, enlaces y foco.
* **Tipografía técnica:** `Inter` + `JetBrains Mono` con `tabular-nums` para códigos ISO (`A.8.15`), reglas Wazuh, puntajes, porcentajes y fechas.
* **Dictámenes IA (Groq):** Renderizados con `AiVerdictPanel` como fichas técnicas estructuradas con borde izquierdo `border-l-brand`, sin burbujas de chat.
