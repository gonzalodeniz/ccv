import { expect, test } from "@playwright/test";

// Humo de H0 (H0-T14): la página placeholder carga a través de Traefik y
// muestra el backend como disponible (frontend → /api/v1/health → backend).
test("la página carga y el backend está disponible", async ({ page }) => {
  await page.goto("/");

  await expect(
    page.getByRole("heading", { name: "ContaVecinos — en construcción" }),
  ).toBeVisible();

  await expect(page.getByTestId("backend-status")).toHaveText("disponible (ok)", {
    timeout: 15_000,
  });
});
