# ADR-02 — PostgreSQL desde el inicio

| Campo | Valor |
|---|---|
| Estado | Aceptado |
| Fecha | 2026-07-02 (registrado 2026-07-03, H0-T16) |

## Contexto

El volumen de datos es pequeño (~100 asientos/año, SPEC-006 §1) y podría
tentarse un arranque con SQLite. Sin embargo, PostgreSQL 16 es requisito del
proyecto (SPEC-007 §1) y el dominio contable exige aritmética decimal exacta
(RF-23) e integridad declarativa fuerte (SPEC-002: índices parciales,
`citext`, CHECK, append-only por permisos).

## Decisión

**PostgreSQL 16 desde el primer commit**, también en los tests de integración
(testcontainers, TST-05 — nunca SQLite). Importes con `numeric(12,2)`; jamás
coma flotante.

## Consecuencias

- Sin migración de motor futura ni sorpresas por diferencias de semántica
  (tipos, transacciones DDL, índices parciales) entre desarrollo y producción.
- Los invariantes de SPEC-002 se apoyan en capacidades reales del motor
  (índice parcial de ejercicio abierto único, permisos append-only del log).
- Coste: los tests de integración necesitan Docker; asumido en SPEC-009.

## Referencias

SPEC-007 §7 (ADR-02) · SPEC-002 §3/§5 · SPEC-009 TST-05 · RF-23.
