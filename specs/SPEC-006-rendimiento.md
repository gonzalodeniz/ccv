# SPEC-006 — Especificación de rendimiento

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-003, SPEC-007, SPEC-009 |

## 1. Contexto de carga

Comunidad pequeña: ≤20 usuarios, ≤10 concurrentes, ~100 asientos/año (~1.000 en
10 años). Los objetivos se dimensionan con **margen 10×** para no tener que
re-arquitecturar: la app debe comportarse bien hasta ~10.000 asientos y 50
usuarios concurrentes en un VPS modesto (2 vCPU / 2 GB RAM).

## 2. Objetivos de latencia (medidos en servidor, p95, con 10.000 asientos)

| ID | Operación | p95 | p99 |
|---|---|---|---|
| PERF-01 | Endpoints CRUD simples (GET/POST unidad) | ≤ 150 ms | ≤ 300 ms |
| PERF-02 | Libro diario paginado (50 filas, con filtros) | ≤ 250 ms | ≤ 500 ms |
| PERF-03 | Libro mayor / resumen anual (agregaciones) | ≤ 500 ms | ≤ 1 s |
| PERF-04 | Render inicial de cada pantalla (frontend, LCP) | ≤ 1 s | ≤ 2 s |
| PERF-05 | Login (incluye Argon2id) | ≤ 800 ms | ≤ 1,2 s |
| PERF-06 | Exportación XLSX/CSV del diario completo | ≤ 5 s | ≤ 10 s |
| PERF-07 | Backup completo | ≤ 60 s | — |
| PERF-08 | Restore completo | ≤ 5 min | — |

## 3. Capacidad y recursos

- **PERF-09** Soportar 50 usuarios concurrentes con tasa de error < 0,1 % (prueba de carga en SPEC-009).
- **PERF-10** Consumo en reposo del stack completo (app+BD+proxy) ≤ 1 GiB RAM; bajo carga de referencia ≤ 1,5 GiB.
- **PERF-11** Tamaño de imagen Docker del backend ≤ 300 MiB; arranque en frío del stack ≤ 30 s.

## 4. Directrices de implementación

- **PERF-12** Backend asíncrono (FastAPI + SQLAlchemy 2 async + asyncpg); pool de conexiones dimensionado (mín 2, máx 10).
- **PERF-13** Sin problemas N+1: cargas con `selectinload`/joins explícitos; test de conteo de queries en endpoints de listado.
- **PERF-14** Índices obligatorios: `apunte(cuenta_id)`, `asiento(ejercicio_id, fecha)`, `recibo(propiedad_id, ejercicio_id, mes)`, `log_auditoria(ts)`, más los UNIQUE de SPEC-002. Toda consulta de informe con `EXPLAIN` revisado.
- **PERF-15** Agregaciones del mayor/resumen calculadas en SQL (GROUP BY), no en Python. Caché en memoria opcional con invalidación al confirmar asientos (no requisito inicial dada la carga).
- **PERF-16** Paginación de servidor obligatoria en todo listado (máx. 200 filas/página).
- **PERF-17** Exportaciones y backup/restore como tareas en segundo plano (no bloquean workers HTTP); streaming de ficheros grandes.
- **PERF-18** Frontend: bundle inicial ≤ 300 KiB gzip, code-splitting por ruta, activos estáticos con caché inmutable (hash en nombre).

## 5. Presupuestos degradables

Si un objetivo se incumple, se abre incidencia con prioridad alta; ningún release
puede empeorar un p95 vigente en > 20 % (regresión bloqueante, ver SPEC-009 §6).
