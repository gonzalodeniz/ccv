# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/);
versionado **SemVer** (OPS-16). Cada release lista sus cambios con los IDs de
requisito que satisface (convención CLAUDE.md).

## [Unreleased]

### Añadido

- Walking skeleton del hito H0 (release 1): estructura de monorepo
  (SPEC-007 §3), backend FastAPI con health/readiness y logging JSON
  (OPS-17, OPS-19), Alembic async con migración inicial (DC-06), frontend
  React+TS placeholder, imágenes Docker sin root (SEC-19), stack Docker
  Compose de desarrollo con Traefik y redes separadas (DC-01..06), Makefile
  de operaciones (SPEC-007 §5), puertas de calidad activas (cobertura ≥90 %,
  TST-01/02), tests de integración con testcontainers (TST-05/06), e2e de
  humo con Playwright y auditoría de dependencias e imágenes (SEC-26).
