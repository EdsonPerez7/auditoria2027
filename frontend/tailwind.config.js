/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        canvas: "var(--color-canvas)",
        surface: {
          DEFAULT: "var(--color-surface)",
          muted: "var(--color-surface-muted)",
          hover: "var(--color-surface-hover)",
        },
        line: {
          DEFAULT: "var(--color-border)",
          strong: "var(--color-border-strong)",
        },
        ink: {
          DEFAULT: "var(--color-text-primary)",
          secondary: "var(--color-text-secondary)",
          muted: "var(--color-text-muted)",
        },
        sidebar: {
          bg: "var(--color-sidebar-bg)",
          border: "var(--color-sidebar-border)",
          hover: "var(--color-sidebar-hover)",
          active: "var(--color-sidebar-active-bg)",
          text: "var(--color-sidebar-text)",
          muted: "var(--color-sidebar-text-muted)",
          bright: "var(--color-sidebar-text-active)",
        },
        brand: {
          DEFAULT: "var(--color-brand)",
          hover: "var(--color-brand-hover)",
          soft: "var(--color-brand-soft)",
          text: "var(--color-brand-text)",
        },
        accent: {
          info: "var(--color-accent-info)",
          success: "var(--color-accent-success)",
          warning: "var(--color-accent-warning)",
          danger: "var(--color-accent-danger)",
        },
        danger: {
          bg: "var(--color-danger-bg)",
          border: "var(--color-danger-border)",
          text: "var(--color-accent-danger)",
        },
        terminal: {
          bg: "var(--color-terminal-bg)",
          text: "var(--color-terminal-text)",
        },
      },
    },
  },
  plugins: [],
};
