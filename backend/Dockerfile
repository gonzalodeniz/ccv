# syntax=docker/dockerfile:1
# Imagen del backend (SPEC-007 §4): multi-stage sobre python:3.12-slim,
# usuario `app` con UID fijo sin root (SEC-19), tamaño ≤ 300 MiB (PERF-11).
# El healthcheck (GET /health/ready) lo define el compose (DC-06, H0-T08).

FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Capa de dependencias cacheable: solo se invalida si cambia el lockfile.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
RUN uv sync --frozen --no-dev


FROM python:3.12-slim

# Usuario sin privilegios con UID fijo (SEC-19); compatible con
# `no-new-privileges:true` y sistema de ficheros de solo lectura.
RUN groupadd --gid 10001 app && \
    useradd --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app

COPY --from=builder --chown=app:app /app/.venv ./.venv
COPY --chown=app:app src ./src
# migrations/ y alembic.ini en el WORKDIR: los usa el job `migrate` (DC-06)
# y /health/ready para comparar la revisión aplicada con head (OPS-19).
COPY --chown=app:app migrations ./migrations
COPY --chown=app:app alembic.ini ./

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

USER app
EXPOSE 8000

# 2 workers Uvicorn (SPEC-007 §4), app construida por factory (sin efectos en import).
CMD ["uvicorn", "contavecinos.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
