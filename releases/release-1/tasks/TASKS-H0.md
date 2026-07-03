# TASKS-H0 — Backlog del hito H0: Walking skeleton e infraestructura base

| Campo | Valor |
|---|---|
| Release | 1 |
| Hito | H0 — Walking skeleton e infraestructura base (`releases/release-1/PLAN.md` §2) |
| Estado | **En ejecución** — completadas: H0-T01..H0-T14, H0-T16, H0-T17 · en verificación: H0-T15 (GitHub) |
| Fecha | 2026-07-02 |
| Fuentes | `releases/release-1/PLAN.md` (H0, matriz §3), SPEC-007 §2–§6, SPEC-005 (SEC-18, SEC-19, SEC-26), SPEC-010 (OPS-16, OPS-17, OPS-19), SPEC-009 §5 (TST-11) |

**Objetivo del hito** (resumen de PLAN §2/H0): repositorio estructurado según
SPEC-007 §3, stack Docker Compose de desarrollo levantando
`traefik + backend + frontend + db`, Makefile con los objetivos de SPEC-007 §5
operativos, pipeline CI completo con todas las puertas activas, y un backend
que responde `/health` y `/health/ready` tras aplicar una migración Alembic
inicial vacía. Sin ninguna funcionalidad de negocio.

---

## 1. Tareas bloqueantes

**No hay decisiones de producto que bloqueen H0**: revisados los 14 puntos de
PLAN §5, el más temprano bloquea H2 (shell UI, contraseñas temporales,
Argon2id, rate limiting). El supuesto 2 del plan (GitHub Actions como CI, ya
que SPEC-007 admite "GitHub Actions o Jenkins equivalente") se da por aceptado
al aprobar el plan; si no fuera así, afectaría a H0-T15 y debe señalarse **al
aprobar este backlog**, no después.

Sí existe un **hueco de especificación** detectado al descomponer el hito, que
se gestiona como tarea SDD dentro del backlog (H0-T02) y condiciona el arranque
de los esqueletos: SPEC-007 no fija el gestor de dependencias de Python ni la
versión/gestor de paquetes de Node. No se planificará trabajo sobre H0-T03 y
H0-T05 hasta cerrar H0-T02.

---

## 2. Tareas

> Convención de verificación: toda tarea se considera hecha solo si su criterio
> de aceptación es reproducible por otra persona desde un checkout limpio.
> Los commits referencian los IDs de requisito de la tarea (convención CLAUDE.md).

### H0-T01 — Estructura del monorepo ✅

- **Estado**: **Completada** (2026-07-02, commit `433ef7a`). Verificado:
  árbol conforme a SPEC-007 §3; artefactos de build simulados
  (`__pycache__`, `node_modules`, `dist`, `.env`, `acme.json`,
  `test-results`, `.coverage`) todos ignorados con `git check-ignore`;
  Makefile placeholder falla explícitamente (exit 2) hasta H0-T10.
- **Descripción**: crear la estructura de directorios de SPEC-007 §3
  (`backend/`, `frontend/`, `deploy/` con subcarpeta `traefik/`, `Makefile`,
  `.env.example`, `.github/workflows/`) con ficheros placeholder mínimos y
  `.gitignore` raíz (que conserva la exclusión existente de
  `libros-contabilidad/` y añade artefactos de build, entornos y secretos).
- **Requisitos**: SPEC-007 §3; SEC-18 (parcial: `.gitignore` de secretos).
- **Dependencias**: ninguna.
- **Criterio de aceptación**: el árbol del repositorio coincide con SPEC-007 §3;
  `git status` limpio tras un build local no muestra artefactos sin ignorar.
- **Estimación**: S · **Tipo**: infraestructura

### H0-T02 — Aclarar SPEC-007: gestor de dependencias Python y toolchain Node ✅

- **Estado**: **Completada** (2026-07-03). Decisión aprobada por el
  propietario: **uv** (lockfile `uv.lock`) para Python 3.12 y **Node 24 LTS +
  npm** (lockfile `package-lock.json`) para el frontend. SPEC-007 actualizada
  a **v1.2** (tabla de versiones + §1; de paso, §3 incorpora `docs/`).
  npm se elige además porque SPEC-007 §5 y SEC-26 ya nombran `npm audit`.
- **Descripción**: SPEC-007 fija Python 3.12 y React+Vite pero **no especifica**
  el gestor de dependencias/lockfile de Python (uv, poetry, pip-tools…) ni la
  versión de Node y su gestor (npm/pnpm). Proponer opción técnica justificada y
  **actualizar SPEC-007** (tabla de versiones + nota en §1) antes de crear los
  esqueletos. Es decisión técnica con visto bueno del propietario (regla
  CLAUDE.md: dependencias nuevas se anotan en SPEC-007).
- **Requisitos**: SPEC-007 §1 (hueco); proceso SDD de CLAUDE.md.
- **Dependencias**: ninguna. **Bloquea** H0-T03 y H0-T05.
- **Criterio de aceptación**: SPEC-007 versionada (v1.2; el backlog decía v1.1
  pero esa versión la consumió la reorganización documental) nombra herramienta
  y versiones exactas de Python y Node; el propietario ha dado el visto bueno.
- **Estimación**: S · **Tipo**: documentación

### H0-T03 — Esqueleto del backend FastAPI ✅

- **Estado**: **Completada** (2026-07-03, commit `256d056`). Verificado:
  uvicorn arranca; `GET /api/v1/health` → 200 `{"status":"ok"}`;
  `GET /api/v1/health/ready` → 503 sin BD (sin detalles internos en la
  respuesta; traza solo en log); todas las líneas de log validadas como
  JSON (incl. loggers de uvicorn); `ruff check`, `ruff format --check` y
  `mypy --strict` en verde. Un único `type: ignore[call-arg]` justificado
  en `get_settings()` (patrón pydantic-settings). Tests unitarios de
  `/health` quedan en H0-T11 según este backlog.
- **Descripción**: crear `backend/` con la estructura hexagonal de SPEC-007 §2
  (`api/v1`, `core/`, `domain/`, `services/`, `repositories/`, `schemas/`,
  `tasks/`, `main.py`) **vacía de lógica de negocio**; configuración 12-factor
  con `pydantic-settings` leyendo las variables de SPEC-007 §6; logging JSON
  estructurado a stdout (OPS-17); router `health.py` con `GET /health`
  (liveness, sin datos sensibles) y `GET /health/ready` (readiness: BD
  accesible y migraciones al día — la comprobación de migraciones se completa
  en H0-T04).
- **Requisitos**: SPEC-007 §2 y §6; OPS-17; OPS-19.
- **Dependencias**: H0-T01, H0-T02.
- **Criterio de aceptación**: `uvicorn` local arranca; `GET /health` devuelve
  200 con payload mínimo; los logs salen en JSON por stdout; `mypy --strict` y
  `ruff` pasan sobre el paquete (con la config de H0-T11).
- **Estimación**: M · **Tipo**: backend

### H0-T04 — Bootstrap de Alembic con migración inicial vacía ✅

- **Estado**: **Completada** (2026-07-03, commit `771a500`). Verificado
  contra PostgreSQL 16 efímero (docker): BD limpia → 503
  `migrations: pending`; `alembic upgrade head` → 200; `alembic downgrade
  base` → 503; re-upgrade → 200; BD parada → 503 `database: error`.
  env.py toma la URL de la config (SEC-18) y loguea en JSON (OPS-17);
  ruff + mypy --strict en verde (migrations/ incluido en ruff).
- **Descripción**: configurar Alembic en `backend/migrations/` (async, URL desde
  la config de H0-T03) con una migración inicial vacía (sin tablas de negocio —
  eso es H1) y `downgrade` funcional. Completar `/health/ready` para que
  verifique conexión a BD **y** que la revisión Alembic aplicada es la última
  (OPS-19), devolviendo 503 en caso contrario.
- **Requisitos**: SPEC-007 §1 (Alembic); OPS-19; prepara DC-06.
- **Dependencias**: H0-T03.
- **Criterio de aceptación**: `alembic upgrade head` y `alembic downgrade base`
  funcionan contra un PostgreSQL 16 limpio; `/health/ready` devuelve 503 antes
  de migrar y 200 después.
- **Estimación**: S · **Tipo**: backend

### H0-T05 — Esqueleto del frontend React + TypeScript + Vite ✅

- **Estado**: **Completada** (2026-07-03, commits `530157f` + `049319e`).
  Verificado: `npm run build` (tsc -b + vite) sin errores de tipos, bundle
  79,45 kB gzip (≤ 300 KiB, PERF-18); página servida en dev con título
  "ContaVecinos" y proxy `/api` devolviendo el health del backend
  (`{"status":"ok"}` HTTP 200 a través de vite). Node 24 LTS instalado vía
  nvm y fijado con `.nvmrc` + `engines`. Sin tokens de diseño ni shell.
- **Descripción**: crear `frontend/` con Vite + React 18 + TypeScript estricto,
  React Router y TanStack Query instalados (SPEC-007 §1) pero con una única
  página placeholder ("ContaVecinos — en construcción") que consulta
  `GET /api/v1/health` y muestra el estado. **Sin tokens de diseño ni shell de
  navegación** (eso es H2 y depende de A-01). Build de producción funcional.
- **Requisitos**: SPEC-007 §1 (frontend); prepara PERF-18 (code-splitting queda
  para H4).
- **Dependencias**: H0-T01, H0-T02.
- **Criterio de aceptación**: `vite build` genera el bundle sin warnings de
  tipos; la página se sirve en dev y muestra el estado del health del backend.
- **Estimación**: S · **Tipo**: frontend

### H0-T06 — Dockerfile del backend (multi-stage, no root) ✅

- **Estado**: **Completada** (2026-07-03, commit `c695bd4`). Verificado:
  imagen construida (**64 MiB ≤ 300 MiB**, PERF-11); `docker inspect` →
  usuario `app`; proceso en contenedor `uid=10001(app)`; arranca con
  `no-new-privileges:true`; `/health` → 200 con 2 workers; extra:
  Swagger 404 con `ENVIRONMENT=prod` (SEC-14). El registro del tamaño en
  la salida de CI queda cableado en H0-T15.
- **Descripción**: `backend/Dockerfile` multi-stage sobre `python:3.12-slim`,
  usuario `app` con UID fijo, sin root (SEC-19), preparado para
  `no-new-privileges` y FS de solo lectura donde sea posible; entrypoint
  Uvicorn con 2 workers (SPEC-007 §4).
- **Requisitos**: SEC-19; SPEC-007 §4 (servicio `backend`); PERF-11 (parcial:
  medir tamaño, umbral ≤ 300 MiB).
- **Dependencias**: H0-T03.
- **Criterio de aceptación**: la imagen construye; `docker inspect` muestra
  usuario no root; tamaño registrado en la salida de CI y ≤ 300 MiB.
- **Estimación**: S · **Tipo**: infraestructura

### H0-T07 — Dockerfile del frontend (build → nginx-unprivileged) ✅

- **Estado**: **Completada** (2026-07-03, commit `3b13b20`). Verificado:
  imagen construida (22 MiB); página placeholder servida con título
  "ContaVecinos"; fallback SPA → 200 en rutas arbitrarias; Cache-Control
  `immutable` en /assets/ con hash y `no-cache` en HTML (PERF-18);
  proceso `uid=101(nginx)` con `no-new-privileges:true` (SEC-19).
- **Descripción**: `frontend/Dockerfile` multi-stage: build Vite → imagen
  `nginx-unprivileged` sirviendo estáticos, sin root (SEC-19), con caché
  inmutable para activos con hash (prepara PERF-18).
- **Requisitos**: SEC-19; SPEC-007 §4 (servicio `frontend`).
- **Dependencias**: H0-T05.
- **Criterio de aceptación**: la imagen construye y sirve la página placeholder;
  proceso principal sin root.
- **Estimación**: S · **Tipo**: infraestructura

### H0-T08 — Docker Compose de desarrollo (traefik + backend + frontend + db) ✅

- **Estado**: **Completada** (2026-07-03, commit `e8ce6fc`). Verificado:
  down+up deja 4/4 servicios healthy en 14 s con el job `migrate` en
  exit 0; `http://localhost/` sirve el frontend y `/api/v1/health[/ready]`
  responde 200 vía Traefik; `db` sin respuesta desde la red `web` y
  accesible desde `internal` (contenedores de prueba); dashboard solo en
  dev (8090); hot-reload backend (`--reload` + código montado) y vite dev
  server con HMR en 5173. Incidencias del entorno resueltas: el DNS de
  Docker en WSL no resuelve desde contenedores (por eso el dev server
  reutiliza el node_modules del host, imagen node:24 glibc), y el puerto
  80 lo ocupaba el stack `reserva-traefik-test` (retirado con
  autorización del propietario).
- **Descripción**: `deploy/docker-compose.yml` + `docker-compose.override.yml`
  de desarrollo con los cuatro servicios de H0 (el `backup-runner` de SPEC-007
  §4 queda para H9). Debe cumplir: redes separadas `web`/`internal` con `db`
  solo en `internal` (DC-01); secretos vía `env_file`, nada sensible en el YAML
  (DC-02); `restart: unless-stopped` y límites de memoria (DC-03); volúmenes
  con nombre `pgdata` (y `letsencrypt` declarado para H11) (DC-04); override de
  dev con hot-reload, puertos publicados y Swagger activo (DC-05); arranque
  ordenado por healthchecks y **job `migrate` explícito** para Alembic, nunca
  migraciones automáticas silenciosas (DC-06). Traefik v3 enruta `/` al
  frontend y `/api` al backend; su dashboard solo en dev.
- **Requisitos**: DC-01..DC-06 (variante dev); SPEC-007 §4; OPS-19
  (healthchecks `pg_isready` y `GET /health/ready`).
- **Dependencias**: H0-T04, H0-T06, H0-T07.
- **Criterio de aceptación**: desde checkout limpio, `docker compose up` +
  job de migración deja los 4 servicios `healthy`; `http://localhost` sirve el
  frontend y `http://localhost/api/v1/health` responde vía Traefik; `db` no es
  alcanzable desde la red `web` (verificado con un contenedor de prueba).
- **Estimación**: L · **Tipo**: infraestructura

### H0-T09 — `.env.example` y gestión de secretos de desarrollo ✅

- **Estado**: **Completada** (2026-07-03, commit `90cbc45`). Verificado:
  `.env` generado desde el example rellenando los `<GENERAR>` con
  `openssl rand -hex 32` según sus comentarios; `make clean` + `make up`
  deja el stack 4/4 healthy con las credenciales nuevas y readiness 200.
  Sin valores reales en el repo (`.env` ignorado, comprobado con
  `git check-ignore`). Incluye también las variables `POSTGRES_*` del
  servicio db, documentadas.
- **Descripción**: completar `.env.example` con **todas** las variables de
  SPEC-007 §6 (`DATABASE_URL`, `SECRET_KEY`, `ENCRYPTION_KEY`,
  `BACKUP_PASSPHRASE`, `ENVIRONMENT`, `ALLOWED_HOSTS`, `SESSION_TTL_MINUTES`,
  `RATE_LIMIT_*`, `SMTP_*`, `OTEL_EXPORTER_OTLP_ENDPOINT`), documentadas una a
  una, **sin valores reales** (SEC-18); documentar cómo generar los secretos de
  desarrollo.
- **Requisitos**: SEC-18; SPEC-007 §6; DC-02.
- **Dependencias**: H0-T03, H0-T08.
- **Criterio de aceptación**: copiar `.env.example` → `.env`, rellenar según sus
  comentarios y `make up` funciona; ningún secreto real en el repositorio
  (revisión del diff + patrón en `.gitignore`).
- **Estimación**: S · **Tipo**: seguridad

### H0-T10 — Makefile con los objetivos de SPEC-007 §5 ✅

- **Estado**: **Completada** (2026-07-03, commit `5e7344e`). Verificado
  objetivo a objetivo: operativos con exit 0 (help autodocumentado, up,
  down, logs, ps, build, migrate, migration —revisión de prueba generada
  y retirada—, lint, test, coverage, audit, clean; shell/dbshell probados
  vía exec); diferidos con exit 2 y mensaje del hito (seed, backup,
  restore, prod-up/down). **La puerta `make audit` (SEC-26) detectó 2
  críticas + 1 alta reales en vitest/vite → actualizados a vitest 4 /
  vite 7 / plugin-react 5 (SEC-28), npm audit a 0.** Trivy con
  `--ignore-unfixed` documentado (CVE perl-base en python:3.12-slim con
  fix_deferred, sin parche accionable). `test-e2e` orquesta el stack y
  delega en `npm run test:e2e`: su verificación final llega con el humo
  de H0-T14.
- **Descripción**: implementar el Makefile autodocumentado (`make help` por
  defecto) con todos los objetivos de SPEC-007 §5. Operativos en H0: `help`,
  `up`, `down`, `logs`, `ps`, `build`, `migrate`, `migration`, `shell`,
  `dbshell`, `lint`, `format`, `test`, `test-e2e` (humo), `coverage`, `audit`,
  `clean`. Los que dependen de hitos futuros (`seed` → H1/H8, `backup`/
  `restore` → H9, `prod-up`/`prod-down` → H11) **existen** pero fallan con
  mensaje explícito indicando el hito que los habilita — nunca fallo silencioso
  ni stub que simule éxito.
- **Requisitos**: SPEC-007 §5.
- **Dependencias**: H0-T08 (los objetivos de stack), H0-T11/H0-T12 (lint/test).
- **Criterio de aceptación**: `make help` lista todos los objetivos de SPEC-007
  §5 con descripción; cada objetivo operativo funciona desde checkout limpio;
  los diferidos devuelven código de error y mensaje con el hito.
- **Estimación**: M · **Tipo**: infraestructura

### H0-T11 — Tooling de calidad del backend (puertas activas desde el inicio) ✅

- **Estado**: **Completada** (2026-07-03, commit `964dabe`). Verificado:
  17 tests unitarios reales (config/SEC-18, logging JSON/OPS-17, health y
  todas las ramas de readiness con engine stub, Swagger off en prod);
  cobertura **100 %** líneas y ramas; puerta `fail_under=90` activa y
  probada (exit 1 al 69 % deseleccionando tests, revertido); ruff +
  mypy --strict en verde. La verificación usó los comandos subyacentes
  (`uv run pytest`, `uv run ruff`, `uv run mypy`); el cableado de
  `make lint`/`make coverage` llega en H0-T10. Nota: `create_app` pasó a
  patrón factory de uvicorn (Dockerfile actualizado y reverificado) para
  eliminar la construcción de la app en el import.
- **Descripción**: configurar `ruff` + `ruff format` (CLAUDE.md), `mypy
  --strict`, `pytest` con `pytest-cov`, `--cov-branch` y `fail_under = 90` en
  `pyproject.toml` (TST-01 activo desde H0 aunque el código sea mínimo), y los
  primeros tests unitarios reales (config, formato de logs, respuesta de
  `/health`) — sin tests vacíos ni de "no lanza excepción" (AGENTS.md).
- **Requisitos**: TST-01; TST-03 (sin pragmas injustificados); SPEC-007 §1
  (calidad); base del pipeline SPEC-009 §5.
- **Dependencias**: H0-T03.
- **Criterio de aceptación**: `make lint` y `make coverage` pasan; bajar
  artificialmente la cobertura por debajo del 90 % hace fallar `make coverage`
  (verificado una vez y revertido).
- **Estimación**: M · **Tipo**: CI/CD

### H0-T12 — Tooling de calidad del frontend ✅

- **Estado**: **Completada** (2026-07-03, commit `9d85583`). Verificado:
  ESLint 9 + Prettier en verde; 5 tests RTL del componente placeholder
  (título, disponible, fallo de red, error HTTP, en vuelo); cobertura
  **100 %** con threshold lines=90 en vite.config.ts; exclusiones
  comentadas y justificadas (solo `main.tsx` —cubierto por e2e en
  H0-T14— y `src/test/**`); puerta probada (exit 1 al incluir main.tsx).
  El cableado a `make lint`/`make coverage` llega en H0-T10.
- **Descripción**: configurar ESLint + Prettier y Vitest con proveedor v8 y
  umbral 90 % en `vite.config.ts` (TST-02), con la lista de exclusiones
  explícita y justificada (solo ficheros generados/arranque); test real del
  componente placeholder (render + estado del health con React Testing
  Library).
- **Requisitos**: TST-02; TST-03; SPEC-007 §1 (frontend).
- **Dependencias**: H0-T05.
- **Criterio de aceptación**: `make lint` y `make coverage` incluyen el
  frontend y fallan bajo el 90 %; la lista de exclusiones está comentada en la
  configuración.
- **Estimación**: S · **Tipo**: CI/CD

### H0-T13 — Test de integración de humo con testcontainers ✅

- **Estado**: **Completada** (2026-07-03, commit `666626a`). Verificado con
  el compose de desarrollo **parado**: `make test` levanta su propio
  PostgreSQL 16 (testcontainers) y el test recorre el ciclo completo
  contra BD real (503 pending → upgrade head → 200 → downgrade base →
  503). Fixture `conexion_bd` con transacción + rollback (TST-06) probada
  con test de no-persistencia independiente del orden. 20 tests en total,
  cobertura 100 %. pytest-asyncio (modo auto) añadido como dep de dev.
- **Descripción**: primer test de integración con **PostgreSQL real efímero**
  (testcontainers, nunca SQLite — TST-05): arranca la app, aplica las
  migraciones de H0-T04 y verifica `/health/ready` (503 antes de migrar, 200
  después). Deja montada la infraestructura de fixtures de integración
  (transacción con rollback, TST-06) que H1 ampliará.
- **Requisitos**: TST-05, TST-06 (base; su cobertura completa es de H1);
  OPS-19; etapa "integración" del pipeline SPEC-009 §5.
- **Dependencias**: H0-T04, H0-T11.
- **Criterio de aceptación**: `make test` ejecuta el test de integración
  levantando su propio PostgreSQL 16 sin depender de servicios externos ni del
  compose de desarrollo.
- **Estimación**: M · **Tipo**: CI/CD

### H0-T14 — e2e de humo con Playwright sobre compose efímero ✅

- **Estado**: **Completada** (2026-07-03, commits `f42ef40` + `c61ea31`).
  Verificado: `make test-e2e` (up --build --wait con healthchecks y job
  migrate → Playwright → down incluso en fallo) ejecutado **dos veces
  consecutivas** en verde (1 passed) y sin contenedores residuales. El
  humo comprueba vía Traefik que la página carga y que el backend está
  disponible. Chromium headless shell instalado; vitest restringido a
  src/ para no colisionar con e2e/. Con esto queda también completada la
  verificación pendiente del objetivo `test-e2e` de H0-T10.
- **Descripción**: configurar Playwright y un único e2e de humo: levantar el
  stack compose efímero, abrir `http://localhost`, comprobar que la página
  placeholder carga y que muestra el backend como disponible. Cablearlo a
  `make test-e2e`.
- **Requisitos**: etapa e2e del pipeline SPEC-009 §5; SPEC-007 §1 (Playwright);
  criterio de completado de H0 ("e2e trivial de humo").
- **Dependencias**: H0-T08, H0-T10 (objetivo `test-e2e`).
- **Criterio de aceptación**: `make test-e2e` levanta el stack, pasa el test y
  lo destruye, dejando el entorno limpio (re-ejecutable dos veces seguidas).
- **Estimación**: M · **Tipo**: CI/CD

### H0-T15 — Pipeline CI completo con puertas bloqueantes 🔶

- **Estado**: **Implementada, verificación pendiente en GitHub** (2026-07-03,
  commit `d16bb30`). El workflow sigue el orden exacto de SPEC-009 §5 con 7
  jobs encadenados e incluye la puerta de tamaño de imagen ≤300 MiB
  (PERF-11, pendiente de T06). YAML validado y etapas unit/integración
  simuladas en local (17 + 3 tests en verde con --no-cov; la cobertura la
  aporta el job dedicado). **Pendiente (lo ejecuta el propietario, que
  gestiona GitHub manualmente)**: push del repo, primera ejecución en verde
  sobre main y protección de rama (TST-11). No se marca completada hasta
  confirmar ambos.
- **Descripción**: `.github/workflows/ci.yml` con el orden exacto de SPEC-009
  §5: lint (ruff, mypy --strict, eslint, prettier --check) → tests unitarios
  backend+frontend → integración (testcontainers) → cobertura combinada
  (falla < 90 %) → auditoría `pip-audit` + `npm audit` + `trivy` sobre las
  imágenes, **fallando con vulnerabilidad crítica sin mitigar** (SEC-26) →
  build de imágenes → e2e de humo sobre compose efímero. Activar la protección
  de `main` (TST-11: ningún merge con pipeline en rojo). El job nocturno
  (k6/schemathesis) queda para H10.
- **Requisitos**: TST-11; SEC-26; SPEC-009 §5; SPEC-007 §1 (CI).
- **Dependencias**: H0-T10, H0-T11, H0-T12, H0-T13, H0-T14.
- **Criterio de aceptación**: el pipeline completo está en verde sobre `main`;
  un PR con lint roto, cobertura < 90 % o vulnerabilidad crítica inyectada de
  prueba queda bloqueado para merge.
- **Estimación**: L · **Tipo**: CI/CD

### H0-T16 — Registrar ADR-01..04 como documentos del repositorio ✅

- **Estado**: **Completada** (2026-07-03, commit `f73d802`). Los 4 ADR en
  `docs/adr/` con formato estándar, índice con convención para futuros ADR
  y referencias cruzadas a SPEC-007 §7; revisada la coherencia con el texto
  vigente de la SPEC (ninguna contradicción). ADR-04 anotado "en
  observación" por A-09.
- **Descripción**: crear `docs/adr/` con los cuatro ADR ya decididos y
  resumidos en SPEC-007 §7 (ADR-01 sesiones server-side, ADR-02 PostgreSQL,
  ADR-03 monorepo, ADR-04 sin Redis inicial), en formato ADR estándar
  (contexto, decisión, consecuencias, estado), referenciando la SPEC. No se
  toma ninguna decisión nueva: es formalizar lo aprobado, dejando el cauce
  listo para futuros ADR (p. ej. si A-09 fuerza revisar ADR-04).
- **Requisitos**: SPEC-007 §7; criterio de completado de H0 ("ADR-01..04
  registrados"); PLAN §3 (fila H0).
- **Dependencias**: H0-T01.
- **Criterio de aceptación**: los 4 ADR existen, enlazan a SPEC-007 y ninguno
  contradice el texto vigente de la SPEC.
- **Estimación**: S · **Tipo**: documentación

### H0-T17 — Documentación de arranque y convención de versionado ✅

- **Estado**: **Completada** (2026-07-03, commit `98097f1`). README con
  sección de desarrollo (requisitos, arranque, URLs, comandos) enlazando la
  documentación SDD sin duplicarla; CHANGELOG.md con `[Unreleased]` y
  convención SemVer (OPS-16). El flujo `.env.example → make up` ya quedó
  validado desde cero en H0-T09; la validación por una persona nueva en
  máquina limpia se ejecuta como parte del checklist de H0-T18.
- **Descripción**: README de desarrollo (requisitos previos, `.env`, `make up`,
  URLs locales, cómo ejecutar tests — sin duplicar las SPEC, enlazándolas) y
  `CHANGELOG.md` inicial con la convención SemVer declarada (OPS-16 queda
  activo como convención desde H0; su formalización operativa es de H11).
- **Requisitos**: OPS-16 (convención); PLAN §3 ("OPS-16: convención activa
  desde H0").
- **Dependencias**: H0-T08, H0-T10.
- **Criterio de aceptación**: una persona nueva levanta el stack desde cero
  siguiendo solo el README; `CHANGELOG.md` existe con la entrada `[Unreleased]`.
- **Estimación**: S · **Tipo**: documentación

### H0-T18 — Verificación de cierre del hito

- **Descripción**: ejecutar el checklist de la sección 4 de este documento
  desde un checkout limpio en una máquina distinta a la de desarrollo (o
  contenedor limpio), midiendo el arranque en frío del stack (≤ 30 s, PERF-11)
  y registrando los resultados (tiempos, tamaño de imagen) en el propio
  checklist. Cualquier punto fallido reabre la tarea correspondiente.
- **Requisitos**: criterio de completado de H0 (PLAN §2); PERF-11 (parcial).
- **Dependencias**: todas las anteriores.
- **Criterio de aceptación**: checklist de la sección 4 completo con evidencias
  anotadas (no basta con marcar casillas).
- **Estimación**: S · **Tipo**: infraestructura

---

## 3. Orden de ejecución sugerido

```
H0-T01 ──┬────────────────────────────────► H0-T16 (ADR, en cualquier momento)
         │
H0-T02 ──┤  (bloquea los dos esqueletos)
         │
         ├─► H0-T03 ─► H0-T04 ─► H0-T13 ─┐          [rama backend]
         │        └─► H0-T06 ──┐         │
         │                     │         │
         └─► H0-T05 ─► H0-T07 ─┤         │          [rama frontend]
                  └─► H0-T12 ──┼─────────┤
                               │         │
              H0-T11 (tras T03)┼─────────┤
                               │         │
                               ▼         │
                            H0-T08 ─► H0-T09
                               │
                            H0-T10 ─► H0-T14
                               │         │
                               ▼         ▼
                            H0-T17    H0-T15 (CI, integra todo)
                                         │
                                         ▼
                                      H0-T18 (cierre)
```

- **Paralelizable**: la rama backend (T03→T04→T06/T11/T13) y la rama frontend
  (T05→T07/T12) son independientes tras T02; T16 y la redacción de T09/T17
  pueden avanzar en paralelo con cualquiera.
- **Secuencial obligatorio**: T02 antes de los esqueletos; T08 necesita ambos
  Dockerfiles; T15 es el integrador final y T18 cierra.
- **Camino crítico**: T01 → T02 → T03 → T04 → T06 → T08 → T10 → T14 → T15 → T18.

---

## 4. Definición de "hito completado" (checklist verificable)

Desglose del criterio de completado de H0 en PLAN §2. El hito se cierra solo
con **todas** las casillas marcadas con evidencia (H0-T18):

- [ ] Desde checkout limpio: `cp .env.example .env` (rellenado según sus
      comentarios) + `make up` levanta `traefik + backend + frontend + db`,
      los 4 con healthcheck `healthy`, en **≤ 30 s** de arranque en frío
      (tiempo medido y anotado) — PERF-11.
- [ ] `GET /health` responde 200 sin datos sensibles; `GET /health/ready`
      responde 200 y **verifica realmente** BD accesible y migraciones al día
      (probado el 503 con BD parada y con migración pendiente) — OPS-19.
- [ ] Migraciones solo mediante el job `migrate` explícito / `make migrate`;
      el backend no migra automáticamente al arrancar — DC-06.
- [ ] `db` inaccesible desde la red `web`; redes `web`/`internal` separadas —
      DC-01. Ningún valor sensible en YAML ni en el repositorio; `.env.example`
      completo y sin valores reales — DC-02, SEC-18.
- [ ] Ambas imágenes corren sin root (verificado con `docker inspect`) y la del
      backend ocupa ≤ 300 MiB (tamaño anotado) — SEC-19, PERF-11.
- [ ] `make help` autodocumenta todos los objetivos de SPEC-007 §5; los
      operativos funcionan; los diferidos fallan con mensaje explícito del hito
      que los habilita.
- [ ] Pipeline CI en verde en `main` con todas las etapas en el orden de
      SPEC-009 §5: lint → unit → integración (testcontainers, PostgreSQL real)
      → **cobertura combinada activa con umbral 90 % ya aplicándose** (aunque
      el código sea mínimo) → auditoría pip-audit/npm audit/trivy que falla con
      crítica (SEC-26) → build → e2e de humo — TST-01/02, TST-11.
- [ ] Protección de rama en `main`: imposible mergear con el pipeline en rojo —
      TST-11.
- [ ] `make test-e2e` reproducible dos veces seguidas sin residuos.
- [ ] ADR-01..04 registrados en `docs/adr/` y coherentes con SPEC-007 §7.
- [ ] SPEC-007 actualizada (v1.2) con el toolchain decidido en H0-T02.
- [ ] README de desarrollo validado por un arranque desde cero; `CHANGELOG.md`
      con convención SemVer — OPS-16.
- [ ] Todos los commits del hito referencian IDs de requisito (convención
      CLAUDE.md) — muestreo del log anotado.

---

## 5. Fuera de alcance de H0

Nada de lo siguiente debe aparecer en el trabajo de este backlog (si surge la
tentación, es señal de desbordamiento hacia otro hito):

- **Tablas o modelos de negocio de SPEC-002** (usuario, ejercicio, cuenta,
  asiento…): la migración inicial de H0 es **vacía**. Todo DDL es H1.
- **Autenticación, sesiones, RBAC, CSRF o auditoría** (SPEC-005, SPEC-003 §3):
  H2. En H0 no hay ningún endpoint protegido porque solo existen los health.
- **Semillas de datos** (`make seed`): H1 (admin/plan de cuentas) y H8
  (fixture); en H0 el objetivo existe pero falla con mensaje.
- **Tokens de diseño Atlassian, shell de navegación o cualquier pantalla de
  SPEC-004**: H2/H4, pendiente además de la decisión A-01.
- **Servicio `backup-runner`, backups y restore** (SPEC-010): H9. El volumen
  `backups` ni se declara todavía.
- **Compose de producción, Traefik con Let's Encrypt/TLS real, cabeceras de
  seguridad y rate limiting** (SEC-12..15, SEC-17, DC-05 prod): H10/H11. En H0
  solo existe la variante de desarrollo.
- **Job nocturno de CI (k6, schemathesis)**: H10. El pipeline de H0 es el de
  push/PR.
- **Observabilidad OpenTelemetry (OPS-18)**: los logs JSON (OPS-17) sí son de
  H0; la instrumentación OTel se introduce con los primeros endpoints de
  negocio (H2/H3).
- Resolver por cuenta propia cualquier punto de PLAN §5: las decisiones siguen
  el cauce SDD (propietario + actualización de SPEC).

---

*Siguiente paso: revisar y aprobar este backlog; tras cerrar H0-T02, arrancar
por el camino crítico con las ramas backend y frontend en paralelo. El backlog
de H1 se derivará en una sesión posterior, una vez H0 esté cerrado.*
