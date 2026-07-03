# ContaVecinos — Makefile de operaciones (SPEC-007 §5)
# Autodocumentado: `make` (o `make help`) lista los objetivos disponibles.
# Los objetivos de hitos futuros existen pero fallan con mensaje explícito.

SHELL := /bin/bash
.DEFAULT_GOAL := help

# Stack de desarrollo (docker-compose.yml + override, DC-05)
COMPOSE := docker compose -f deploy/docker-compose.yml -f deploy/docker-compose.override.yml
# Solo base: imágenes de producción (backend y frontend nginx)
COMPOSE_BASE := docker compose -f deploy/docker-compose.yml
# Backend con uv; frontend con npm usando el Node de .nvmrc si hay nvm
BACKEND := cd backend && uv run
NPM := cd frontend && { [ -s "$$HOME/.nvm/nvm.sh" ] && . "$$HOME/.nvm/nvm.sh" && nvm use > /dev/null 2>&1 || true; } && npm

.PHONY: help up down prod-up prod-down logs ps build migrate migration shell \
        dbshell lint format test test-e2e coverage backup restore seed audit clean

help: ## Lista los objetivos disponibles
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

up: ## Levanta el stack de desarrollo (incluye job migrate, DC-06)
	$(COMPOSE) up -d

down: ## Para el stack de desarrollo
	$(COMPOSE) down

prod-up: ## Stack de producción [disponible en H11]
	@echo "ERROR: 'prod-up' se habilita en el hito H11 (docker-compose.prod.yml, OPS-14)." >&2; exit 2

prod-down: ## Parar producción [disponible en H11]
	@echo "ERROR: 'prod-down' se habilita en el hito H11 (docker-compose.prod.yml, OPS-14)." >&2; exit 2

logs: ## Logs en seguimiento (make logs s=servicio)
	$(COMPOSE) logs -f $(s)

ps: ## Estado de los servicios
	$(COMPOSE) ps

build: ## Reconstruye las imágenes de producción (backend y frontend)
	$(COMPOSE_BASE) build

migrate: ## Aplica migraciones Alembic (job explícito, DC-06)
	$(COMPOSE) run --rm migrate

migration: ## Genera una migración (make migration m="mensaje")
	@test -n "$(m)" || { echo 'ERROR: falta el mensaje: make migration m="..."' >&2; exit 2; }
	cd backend && uv run --env-file ../.env alembic revision -m "$(m)"

shell: ## Shell en el contenedor del backend
	$(COMPOSE) exec backend bash

dbshell: ## psql en la base de datos
	$(COMPOSE) exec db sh -c 'psql -U $$POSTGRES_USER -d $$POSTGRES_DB'

lint: ## ruff + mypy --strict (backend) y eslint + prettier (frontend)
	$(BACKEND) ruff check src migrations tests
	$(BACKEND) ruff format --check src migrations tests
	$(BACKEND) mypy
	$(NPM) run lint

format: ## ruff format (backend) y prettier --write (frontend)
	$(BACKEND) ruff format src migrations tests
	$(NPM) run format

test: ## Tests backend (pytest, puerta de cobertura incluida) y frontend (vitest)
	$(BACKEND) pytest
	$(NPM) test

coverage: ## Cobertura con umbral 90 % — falla por debajo (TST-01/02)
	$(BACKEND) pytest
	$(NPM) run coverage

test-e2e: ## e2e Playwright sobre stack efímero (espera healthchecks, DC-06)
	$(COMPOSE) up -d --build --wait --wait-timeout 240
	$(NPM) run test:e2e || { $(COMPOSE) down; exit 1; }
	$(COMPOSE) down

backup: ## Copia de seguridad manual [disponible en H9]
	@echo "ERROR: 'backup' se habilita en el hito H9 (OPS-01..07, RF-80)." >&2; exit 2

restore: ## Restauración de copia [disponible en H9]
	@echo "ERROR: 'restore' se habilita en el hito H9 (OPS-08..13, RF-81)." >&2; exit 2

seed: ## Datos de demostración [disponible en H1 (admin/plan de cuentas) y H8 (fixture)]
	@echo "ERROR: 'seed' se habilita en el hito H1; la fixture completa llega en H8 (TST-07)." >&2; exit 2

# SEC-26: falla con vulnerabilidad crítica SIN MITIGAR. --ignore-unfixed omite
# CVEs sin parche disponible en la distro (no accionables, p. ej. fix_deferred
# de Debian); se reevalúan en cada ejecución al llegar el fix.
audit: ## pip-audit + npm audit + trivy; falla con vulnerabilidad crítica (SEC-26)
	cd backend && uvx pip-audit
	$(NPM) audit --audit-level=critical
	$(COMPOSE_BASE) build
	docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
		aquasec/trivy:latest image --severity CRITICAL --ignore-unfixed --exit-code 1 --quiet contavecinos-backend:dev
	docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
		aquasec/trivy:latest image --severity CRITICAL --ignore-unfixed --exit-code 1 --quiet contavecinos-frontend:dev

clean: ## Limpia artefactos de build/test y volúmenes del stack
	$(COMPOSE) down -v --remove-orphans
	rm -rf backend/.pytest_cache backend/.mypy_cache backend/.ruff_cache \
		backend/htmlcov backend/.coverage frontend/coverage frontend/dist \
		frontend/test-results frontend/playwright-report frontend/tsconfig.tsbuildinfo
