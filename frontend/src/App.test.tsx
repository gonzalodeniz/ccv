import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { App } from "./App";

function renderApp() {
  // Sin reintentos: los tests de error no deben esperar al backoff de TanStack Query.
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>,
  );
}

function stubFetch(respuesta: Partial<Response> | Error) {
  const mock =
    respuesta instanceof Error
      ? vi.fn().mockRejectedValue(respuesta)
      : vi.fn().mockResolvedValue(respuesta as Response);
  vi.stubGlobal("fetch", mock);
  return mock;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("App (página placeholder H0)", () => {
  it("muestra el título del proyecto", () => {
    stubFetch({ ok: true, json: async () => ({ status: "ok" }) });
    renderApp();

    expect(
      screen.getByRole("heading", { name: "ContaVecinos — en construcción" }),
    ).toBeInTheDocument();
  });

  it("muestra el backend como disponible cuando /api/v1/health responde ok", async () => {
    const mock = stubFetch({ ok: true, json: async () => ({ status: "ok" }) });
    renderApp();

    expect(await screen.findByText("disponible (ok)")).toBeInTheDocument();
    expect(mock).toHaveBeenCalledWith("/api/v1/health");
  });

  it("muestra 'no disponible' si la petición falla por red", async () => {
    stubFetch(new Error("conexión rechazada"));
    renderApp();

    expect(await screen.findByText("no disponible")).toBeInTheDocument();
  });

  it("muestra 'no disponible' si el backend responde con error HTTP", async () => {
    stubFetch({ ok: false, status: 503 });
    renderApp();

    expect(await screen.findByText("no disponible")).toBeInTheDocument();
  });

  it("muestra 'comprobando…' mientras la petición está en vuelo", () => {
    stubFetch({ ok: true, json: () => new Promise<never>(() => {}) });
    renderApp();

    expect(screen.getByTestId("backend-status")).toHaveTextContent("comprobando…");
  });
});
