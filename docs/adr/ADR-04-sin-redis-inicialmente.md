# ADR-04 — Sin Redis inicialmente

| Campo | Valor |
|---|---|
| Estado | Aceptado (en observación: A-09 del PLAN puede forzar su revisión) |
| Fecha | 2026-07-02 (registrado 2026-07-03, H0-T16) |

## Contexto

Las tareas de fondo (backups, exportaciones — PERF-17) podrían resolverse con
`arq` + Redis, pero la carga real es mínima (SPEC-006 §1: ≤10 usuarios
concurrentes) y añadir un servicio más contradice YAGNI y el presupuesto de
recursos (PERF-10).

## Decisión

Empezar con **`BackgroundTasks` de FastAPI + tabla de tareas** en PostgreSQL.
El contrato API (`202` + task id, SPEC-003 §11) no cambia si en el futuro se
migra a `arq`/Redis.

## Consecuencias

- Un servicio menos que desplegar, vigilar y respaldar.
- Límite conocido: los contadores en memoria por proceso no sirven para rate
  limiting exacto con 2 workers (riesgo A-09 del PLAN §0); el mecanismo
  definitivo de SEC-04/SEC-15 se decide en H2/H10 y, si requiere Redis, se
  registrará un ADR nuevo que sustituya a este y actualizará SPEC-007.
- Las tareas de fondo mueren con el proceso; aceptable para backups y
  exportaciones cortas (PERF-06/07), reevaluable en H9.

## Referencias

SPEC-007 §1/§7 (ADR-04) · PLAN release-1 §0 (A-09) · PERF-10/17 · SPEC-003 §11.
