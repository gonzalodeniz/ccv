// Matchers de jest-dom para Vitest (toBeInTheDocument, etc.).
import "@testing-library/jest-dom/vitest";

import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// Sin `globals: true`, el auto-cleanup de Testing Library no se registra:
// hay que desmontar el DOM tras cada test explícitamente.
afterEach(() => {
  cleanup();
});
