import process from "node:process";

import { defineConfig } from "@playwright/test";

// e2e sobre el stack Docker Compose (SPEC-009 §3.5): el stack lo orquesta
// `make test-e2e`; aquí solo se define contra qué URL se ejecuta.
export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  retries: 0,
  reporter: [["list"]],
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost",
  },
});
