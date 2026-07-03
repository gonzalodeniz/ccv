import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// En desarrollo local sin compose, /api se proxya al backend en :8000.
// En el stack Docker es Traefik quien enruta /api al backend (DC-05, H0-T08).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
