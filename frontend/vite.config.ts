import process from "node:process";

import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Proxy /api del dev server: localhost en local, http://backend:8000 dentro
// del compose (VITE_PROXY_TARGET, DC-05). En el stack, Traefik también
// enruta /api directamente al backend (H0-T08).
const proxyTarget = process.env.VITE_PROXY_TARGET ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": proxyTarget,
    },
  },
  test: {
    environment: "jsdom",
    // Solo tests unitarios de src/; los e2e/ los ejecuta Playwright.
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
    setupFiles: ["src/test/setup.ts"],
    coverage: {
      provider: "v8",
      include: ["src/**"],
      // TST-02/TST-03 — exclusiones justificadas (solo arranque y soporte de test):
      // - src/main.tsx: montaje del root y wiring de providers, sin lógica testeable;
      //   se ejercita end-to-end en H0-T14 (Playwright).
      // - src/test/**: utilidades de los propios tests.
      exclude: ["src/main.tsx", "src/test/**"],
      thresholds: {
        lines: 90,
      },
    },
  },
});
