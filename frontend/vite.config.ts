import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// En desarrollo local sin compose, /api se proxya al backend en :8000.
// En el stack Docker es Traefik quien enruta /api al backend (DC-05, H0-T08).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
  test: {
    environment: "jsdom",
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
