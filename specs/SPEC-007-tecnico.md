# SPEC-007 — Especificación técnica

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.2 |
| Fecha | 2026-07-03 |
| Dependencias | Todas |

| Versión | Fecha | Cambio | Impacto en otras SPEC |
|---|---|---|---|
| 1.0 | 2026-07-02 | Versión inicial aprobada | — |
| 1.1 | 2026-07-02 | §3: se añade el directorio `releases/` (planes y backlogs por release) a la estructura del repositorio | Ninguno |
| 1.2 | 2026-07-03 | §1: toolchain fijado — **uv** como gestor de dependencias Python (lockfile `uv.lock`) y **Node 24 LTS + npm** para el frontend (H0-T02, aprobado por el propietario). §3: se añade `docs/` (ADR y documentación no normativa) | Ninguno (SPEC-009/SEC-26 ya asumen `npm audit`) |

## 1. Stack tecnológico

### Backend (prioridad del proyecto)

| Componente | Elección | Justificación |
|---|---|---|
| Lenguaje | **Python 3.12** | Requisito del proyecto |
| Dependencias | **uv** (lockfile `uv.lock`; fija también la versión de Python) | Resolución determinista y rápida en CI; `pyproject.toml` estándar PEP 621 compartido con ruff/mypy/pytest |
| Framework | **FastAPI** | OpenAPI nativo (API-first, RN-02), async, Pydantic |
| ORM | SQLAlchemy 2.x (async) + asyncpg | Tipado, rendimiento (PERF-12) |
| Migraciones | **Alembic** | Estándar del equipo |
| Validación | Pydantic v2 | SEC-11 |
| Auth | Sesiones server-side + Argon2id (`argon2-cffi`) + `pyotp` (TOTP) | SPEC-005 |
| Tareas de fondo | `arq` (Redis) o `BackgroundTasks`* | Backups, exportaciones (PERF-17) |
| Exportación | `openpyxl` (XLSX), `csv` stdlib, `weasyprint` (PDF) | RF-24, RF-71 |
| Observabilidad | OpenTelemetry (trazas+métricas) → OTLP; logs JSON estructurados | SPEC-010 |
| Calidad | `ruff`, `ruff format`, `mypy --strict`, `pytest` | CLAUDE.md |

\* Decisión: empezar con `BackgroundTasks` + tabla de tareas; migrar a `arq`+Redis
solo si aparece necesidad real (YAGNI). El contrato de API (`202` + task id) no cambia.

### Frontend

| Componente | Elección |
|---|---|
| Toolchain | **Node 24 LTS + npm** (lockfile `package-lock.json`; coherente con `npm audit` en `make audit` y CI, SEC-26) |
| Framework | **React 18 + TypeScript + Vite** |
| UI kit | Componentes propios con tokens Atlassian (SPEC-004) — evaluar `@atlaskit/*` si la licencia lo permite |
| Estado servidor | TanStack Query |
| Router | React Router |
| Tests | Vitest + React Testing Library; Playwright (e2e) |

### Infraestructura

| Componente | Elección |
|---|---|
| BD | **PostgreSQL 16** (requisito) |
| Reverse proxy / TLS | **Traefik v3** + Let's Encrypt (SEC-17) |
| Contenedores | **Docker Compose** (requisito) |
| CI | GitHub Actions (o Jenkins equivalente): lint → tests → cobertura → escaneo → build |

## 2. Arquitectura del backend (hexagonal ligera)

```
src/contavecinos/
├── api/            # Routers FastAPI (adaptador HTTP). Sin lógica de negocio.
│   └── v1/         # auth.py, usuarios.py, ejercicios.py, cuentas.py,
│                   # asientos.py, mayor.py, propiedades.py, recibos.py,
│                   # derramas.py, informes.py, admin.py, health.py
├── core/           # config (pydantic-settings), seguridad, errores, logging
├── domain/         # Entidades y reglas puras (cuadre, cierre, reparto derrama)
├── services/       # Casos de uso (orquestación, transacciones)
├── repositories/   # Acceso a datos (SQLAlchemy). Único lugar con queries.
├── schemas/        # DTOs Pydantic de entrada/salida (contrato SPEC-003)
├── tasks/          # Backups, exportaciones, restore
└── main.py
migrations/         # Alembic
tests/              # SPEC-009
```

Reglas:
- `domain/` no importa de `api/` ni de `repositories/` (dependencias hacia dentro).
- Transacción por caso de uso: un `service` = una unidad de trabajo.
- Los importes viajan como `Decimal` de extremo a extremo (RF-23).

## 3. Estructura del repositorio

```
contavecinos/
├── CLAUDE.md
├── specs/                    # Estas especificaciones (transversales a releases)
├── docs/                     # No normativo: ADR (docs/adr/), runbook (SPEC-010 §4)
├── releases/                 # Un directorio por release: release-N/
│   └── release-N/
│       ├── PLAN.md           # Plan de implementación de la release
│       └── tasks/            # Backlogs por hito: TASKS-Hxx.md
├── backend/                  # §2
├── frontend/
├── deploy/
│   ├── docker-compose.yml
│   ├── docker-compose.override.yml   # desarrollo
│   ├── docker-compose.prod.yml
│   └── traefik/
├── Makefile
├── .env.example
└── .github/workflows/ci.yml
```

## 4. Docker Compose (especificación, no implementación)

Servicios y contratos entre ellos:

| Servicio | Imagen | Notas |
|---|---|---|
| `traefik` | traefik:v3 | Puertos 80/443. ACME Let's Encrypt. Dashboard deshabilitado en prod. |
| `backend` | build `backend/Dockerfile` (multi-stage, python:3.12-slim, usuario no root, SEC-19) | Uvicorn, 2 workers. Healthcheck `GET /health/ready`. Solo expuesto vía Traefik. |
| `frontend` | build `frontend/Dockerfile` (build Vite → nginx-unprivileged) | Sirve estáticos; `/api` lo enruta Traefik al backend. |
| `db` | postgres:16-alpine | Volumen `pgdata`. Sin puerto publicado en prod. Healthcheck `pg_isready`. `shm_size` ajustado. |
| `backup-runner` | mismo build que backend (entrypoint distinto) | Ejecuta backups programados (cron interno) y atiende restore; credencial de BD separada (SEC-10). Volumen `backups`. |

Requisitos transversales del compose:
- **DC-01** Redes separadas: `web` (traefik↔frontend/backend) y `internal` (backend↔db↔backup-runner); `db` solo en `internal`.
- **DC-02** Secretos vía `env_file`/Docker secrets; ningún valor sensible en el YAML.
- **DC-03** `restart: unless-stopped`, límites de recursos (`mem_limit`) acordes a PERF-10.
- **DC-04** Volúmenes con nombre: `pgdata`, `backups`, `letsencrypt`.
- **DC-05** Overrides: desarrollo (hot-reload, puertos publicados, Swagger activo, mailhog opcional) vs producción (SEC-14, SEC-17).
- **DC-06** Arranque ordenado por healthchecks (`depends_on: condition: service_healthy`); migraciones Alembic como paso de arranque explícito (job `migrate`), nunca automáticas silenciosas en prod.

## 5. Makefile (contrato de objetivos)

| Objetivo | Acción |
|---|---|
| `make help` | Lista objetivos (autodocumentado, por defecto) |
| `make up` / `make down` | Levantar / parar stack de desarrollo |
| `make prod-up` / `make prod-down` | Stack de producción (`-f docker-compose.yml -f docker-compose.prod.yml`) |
| `make logs [s=servicio]` | Logs en seguimiento |
| `make ps` | Estado de servicios |
| `make build` | Reconstruir imágenes |
| `make migrate` | Aplicar migraciones Alembic |
| `make migration m="mensaje"` | Generar migración |
| `make shell` / `make dbshell` | Shell en backend / psql en la BD |
| `make lint` | ruff + mypy + eslint |
| `make format` | ruff format + prettier |
| `make test` | Tests unitarios + integración (backend y frontend) |
| `make test-e2e` | Playwright contra stack efímero |
| `make coverage` | Cobertura con umbral 90 % (falla por debajo, SPEC-009) |
| `make backup` | Copia de seguridad manual (SPEC-010) |
| `make restore f=fichero` | Restauración con confirmación interactiva |
| `make seed` | Datos de demostración (solo desarrollo) |
| `make audit` | pip-audit + npm audit + trivy (SEC-26) |
| `make clean` | Limpieza de artefactos y volúmenes de test |

## 6. Configuración (12-factor)

Variables mínimas (todas documentadas en `.env.example`):
`DATABASE_URL`, `SECRET_KEY` (sesiones), `ENCRYPTION_KEY` (TOTP/backups),
`BACKUP_PASSPHRASE`, `ENVIRONMENT` (`dev|prod`), `ALLOWED_HOSTS`,
`SESSION_TTL_MINUTES`, `RATE_LIMIT_*`, `SMTP_*` (opcional, reseteo de contraseña),
`OTEL_EXPORTER_OTLP_ENDPOINT` (opcional).

## 7. Decisiones registradas (ADR resumidas)

- **ADR-01** Sesiones server-side en lugar de JWT: app monolítica con un solo
  frontend; revocación inmediata y menor superficie (SEC-06).
- **ADR-02** PostgreSQL desde el inicio pese al volumen pequeño: requisito del
  proyecto y evita migración futura; `numeric` exacto para importes.
- **ADR-03** Monorepo backend+frontend: un solo ciclo de despliegue, comunidad única.
- **ADR-04** Sin Redis inicialmente (ver §1, tareas de fondo): añadirlo requiere ADR nuevo.
