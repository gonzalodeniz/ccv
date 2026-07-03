# ADR-03 — Monorepo backend + frontend

| Campo | Valor |
|---|---|
| Estado | Aceptado |
| Fecha | 2026-07-02 (registrado 2026-07-03, H0-T16) |

## Contexto

ContaVecinos sirve a una única comunidad, con un solo entorno de producción y
un ciclo de despliegue conjunto (SPEC-010 OPS-14). El contrato API-first
(SPEC-003) es la única frontera entre backend y frontend.

## Decisión

**Un único repositorio** con `backend/`, `frontend/`, `deploy/`, `specs/` y
`releases/` (estructura en SPEC-007 §3).

## Consecuencias

- Un solo pipeline CI con puertas combinadas (cobertura backend+frontend,
  SPEC-009 §5) y releases atómicas: API y consumidor cambian en el mismo PR.
- La trazabilidad SDD (SPEC → PLAN → TASKS → código) vive junta y los commits
  referencian IDs de requisito de forma uniforme (CLAUDE.md).
- Coste asumido: tooling doble (uv + npm) en el mismo repo, ya normalizado
  vía Makefile (SPEC-007 §5).

## Referencias

SPEC-007 §3/§7 (ADR-03) · SPEC-009 §5 · SPEC-010 OPS-14.
