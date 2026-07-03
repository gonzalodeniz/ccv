import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router-dom";

import { App } from "./App";

const queryClient = new QueryClient();

// Una única ruta placeholder; la navegación real (shell SPEC-004 §3) es de H2/H4.
const router = createBrowserRouter([{ path: "/", element: <App /> }]);

const rootElement = document.getElementById("root");
if (rootElement === null) {
  throw new Error("No existe el elemento #root en index.html");
}

createRoot(rootElement).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </StrictMode>,
);
