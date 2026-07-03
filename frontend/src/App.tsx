import { useQuery } from "@tanstack/react-query";

interface HealthResponse {
  status: string;
}

async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch("/api/v1/health");
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  return (await response.json()) as HealthResponse;
}

function backendStatusText(
  isPending: boolean,
  isError: boolean,
  data: HealthResponse | undefined,
): string {
  if (isPending) {
    return "comprobando…";
  }
  if (isError || data === undefined) {
    return "no disponible";
  }
  return `disponible (${data.status})`;
}

export function App() {
  const { data, isPending, isError } = useQuery({
    queryKey: ["health"],
    queryFn: fetchHealth,
  });

  return (
    <main>
      <h1>ContaVecinos — en construcción</h1>
      <p>
        Estado del backend:{" "}
        <span data-testid="backend-status">{backendStatusText(isPending, isError, data)}</span>
      </p>
    </main>
  );
}
