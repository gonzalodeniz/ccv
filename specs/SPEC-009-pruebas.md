# SPEC-009 — Estrategia de pruebas y cobertura

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-008, SPEC-006, SPEC-005 |

## 1. Objetivo de cobertura (requisito del proyecto)

- **TST-01** Cobertura de líneas y ramas del **backend ≥ 90 %** (`pytest-cov`,
  `--cov-branch`, `fail_under = 90` en `pyproject.toml`). El CI **falla** por debajo.
- **TST-02** Cobertura del **frontend ≥ 90 %** en líneas (Vitest + v8 provider,
  umbral en `vite.config.ts`). Excluidos únicamente ficheros generados y de arranque
  (lista explícita y justificada en la configuración).
- **TST-03** Prohibido excluir código de cobertura con pragmas sin comentario
  justificativo y revisión.
- **TST-04** La cobertura es un mínimo, no un objetivo: los módulos de dominio
  (cuadre, cierre, reparto de derramas, cálculo del mayor) apuntan a ~100 %.

## 2. Pirámide de pruebas

| Nivel | Herramienta | Alcance | Proporción orientativa |
|---|---|---|---|
| Unitarias | pytest / Vitest | dominio, servicios con repos falsos, componentes UI | ~70 % |
| Integración | pytest + PostgreSQL efímero (testcontainers) + httpx `AsyncClient` | endpoints reales contra BD real, migraciones incluidas | ~25 % |
| End-to-end | Playwright contra stack Docker Compose completo | flujos de usuario de SPEC-008 | ~5 % |

Reglas:
- **TST-05** Las pruebas de integración usan **PostgreSQL real** (testcontainers),
  nunca SQLite: los `numeric`, `citext` e índices parciales deben probarse tal cual.
- **TST-06** Cada test de integración corre en transacción con rollback o BD
  limpia por módulo; sin dependencia de orden.
- **TST-07** Fixture canónica **`acequia-alta-2025`**: reproduce el libro Excel de
  referencia (86 asientos, 3 pisos, derrama). Es la base de los tests de informes
  (CA-09) y de regresión contable.

## 3. Mapa de pruebas obligatorias

### 3.1 Dominio (unitarias)

- Cuadre de asientos: casos exactos, descuadre por 0,01, importes negativos,
  redondeos `Decimal` (RF-20, RF-23). Incluir **property-based testing**
  (Hypothesis): para cualquier conjunto de apuntes generado, confirmar ⇔ cuadra.
- Cierre de ejercicio: regularización, resultado en 129, apertura siguiente (RF-11, RF-12).
- Reparto de derramas: suma de partes, pagos parciales, exceso rechazado (INV-05).
- Cálculo de mayor y trimestres a partir de asientos (RF-30..32).

### 3.2 API (integración)

- **TST-08** Por cada endpoint de SPEC-003: caso feliz, validación (422),
  no autenticado (401) y **matriz de roles** (403) — generada paramétricamente
  para garantizar que ningún endpoint queda sin test de autorización (SEC-27).
- IDOR: vecino contra recursos de otro piso (CA-02).
- Idempotencia de emisión de recibos (CA-05) y de backups.
- Paginación, filtros y exportaciones (contenido del CSV/XLSX verificado).
- Contrato: validación de respuestas contra el esquema OpenAPI publicado
  (schemathesis en modo smoke sobre los endpoints principales).

### 3.3 Seguridad (integración)

- Bloqueo progresivo y rate limit de login (CA-01).
- Cookies con flags correctos; CSRF rechazado sin token (SEC-06, SEC-07).
- Cabeceras de seguridad (CA-11).
- Log de auditoría escrito en cada acción sensible (SEC-24).

### 3.4 Backup/restore (integración + e2e)

- Ciclo completo backup → mutación → restore sin pérdida (CA-10).
- Fichero corrupto y passphrase incorrecta rechazados sin tocar la BD.
- Backup `pre-restore` creado automáticamente.

### 3.5 End-to-end (Playwright)

Flujos mínimos (sobre stack `make test-e2e`, datos `make seed`):
1. Login (con y sin 2FA) → dashboard por rol.
2. Crear borrador de asiento → ver descuadre en vivo → cuadrar → confirmar → verlo en diario y mayor (CA-03, CA-12).
3. Emitir recibos del mes → registrar cobro agrupado → estado de cuenta a 0 (CA-05, CA-06).
4. Crear derrama → registrar pago → informe (CA-07).
5. Cierre de ejercicio → banner solo lectura → apertura del siguiente (CA-08, CA-12).
6. Backup desde la UI → restore con doble confirmación (CA-10).
7. Accesibilidad: escaneo axe-core sin violaciones críticas en las 6 pantallas principales (UI-04).

### 3.6 Rendimiento (SPEC-006)

- **TST-09** Prueba de carga con **k6** (o Locust) sobre el stack de producción
  local con la fixture ampliada a 10.000 asientos: verifica PERF-01..03 y PERF-09.
  Se ejecuta en CI nocturno/semanal, no en cada push.
- **TST-10** Test de conteo de consultas SQL en endpoints de listado (anti N+1, PERF-13).

## 4. Datos de prueba

- Factories (`factory_boy` / builders TS) para todas las entidades.
- Fixture `acequia-alta-2025` versionada en el repo (JSON/SQL) — es también la
  semilla de `make seed`.
- Ningún dato personal real en fixtures.

## 5. Pipeline CI (orden y puertas)

```
lint (ruff, mypy --strict, eslint, prettier --check)
→ tests unitarios backend + frontend
→ tests integración (testcontainers PostgreSQL)
→ cobertura combinada: FALLA si backend <90 % o frontend <90 %
→ auditoría de dependencias e imagen (SEC-26)
→ build imágenes
→ e2e Playwright sobre compose efímero
→ (nocturno) carga k6 + schemathesis extendido
```

- **TST-11** Ningún merge a `main` con el pipeline en rojo. Sin excepciones "temporales".
- **TST-12** Flaky tests: se cuarentenan con incidencia abierta; máximo 5 días en cuarentena.

## 6. Regresión

- Todo bug corregido incorpora un test que lo reproduce antes del fix.
- Las métricas p95 de PERF-01..03 medidas en el job nocturno se comparan con la
  última release: regresión > 20 % bloquea (PERF, SPEC-006 §5).
