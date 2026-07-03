# ADR-01 — Sesiones server-side en lugar de JWT

| Campo | Valor |
|---|---|
| Estado | Aceptado |
| Fecha | 2026-07-02 (registrado 2026-07-03, H0-T16) |

## Contexto

La aplicación es un monolito con un único frontend propio (SPEC-007), estará
publicada en Internet y maneja datos personales y contables (SPEC-005). Los
requisitos de sesión exigen expiración por inactividad, expiración absoluta,
rotación de identificador e invalidación inmediata en el logout (SEC-06).

## Decisión

Autenticación mediante **sesiones server-side** con cookie `HttpOnly`,
`Secure`, `SameSite=Lax`, en lugar de tokens JWT.

## Consecuencias

- Revocación inmediata: cerrar sesión o desactivar un usuario surte efecto al
  instante, sin esperar expiración de tokens ni mantener listas de revocación.
- Menor superficie de ataque: nada de estado de autenticación descifrable en
  el cliente; el identificador de sesión es aleatorio y opaco (≥128 bits).
- Requiere almacenamiento de sesiones en el servidor; con un solo backend y
  ≤20 usuarios (SPEC-006), el coste es despreciable.
- Exige protección CSRF explícita (SEC-07, token double-submit), ya prevista.

## Referencias

SPEC-007 §7 (ADR-01) · SPEC-005 SEC-06/SEC-07 · SPEC-003 §3.
