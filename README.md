# ContaVecinos (SDD)

Contabilidad web para comunidades de vecinos pequeñas y autogestionadas.
Alcance derivado del análisis del libro real `Libro_de_Contabilidad_2025.xlsm`
(comunidad de 3 pisos, partida doble simplificada).

> **Estado del proyecto**: especificaciones aprobadas y plan de la release 1
> derivado (pendiente de aprobación). No existe todavía código. Siguiente paso
> del ciclo SDD: aprobar el plan y el backlog de H0, y arrancar el hito H0.

## Organización documental

| Ruta | Contenido |
|---|---|
| `specs/` | Especificaciones normativas (SPEC-001..010), transversales a todas las releases |
| `releases/release-1/PLAN.md` | Plan de implementación de la release 1 (hitos H0–H12, trazabilidad, decisiones pendientes) |
| `releases/release-1/tasks/` | Backlogs de tareas por hito (`TASKS-H0.md`, …) |
| `CLAUDE.md` | Metodología SDD, cadena SPEC → PLAN → TASKS, reglas para agentes y convenciones |
| `docs/` | Documentación no normativa (ADR, runbook — se puebla a partir del hito H0) |

## Especificaciones

| Fichero | Especificación |
|---|---|
| `specs/SPEC-001-funcional.md` | Requisitos funcionales (RF) y reglas de negocio |
| `specs/SPEC-002-dominio.md` | Modelo de dominio y esquema PostgreSQL |
| `specs/SPEC-003-contrato-api.md` | Contrato REST completo (API-first) |
| `specs/SPEC-004-visual-ui.md` | UI/UX estilo Jira (Atlassian Design System) |
| `specs/SPEC-005-seguridad.md` | Autenticación, RBAC, hardening, RGPD |
| `specs/SPEC-006-rendimiento.md` | Objetivos de latencia y capacidad |
| `specs/SPEC-007-tecnico.md` | Stack (Python/FastAPI, PostgreSQL 16), arquitectura, Docker Compose, Makefile |
| `specs/SPEC-008-aceptacion.md` | Criterios de aceptación (Gherkin) |
| `specs/SPEC-009-pruebas.md` | Estrategia de tests, cobertura ≥90 %, e2e |
| `specs/SPEC-010-operaciones.md` | Backup/restore, despliegue, observabilidad |

## Decisiones clave (resumen)

- **Backend prioritario**: Python 3.12 + FastAPI; toda acción de negocio expone API (API-first).
- **BD**: PostgreSQL 16 + Alembic; importes `numeric(12,2)`, nunca float.
- **Seguridad**: publicada en Internet ⇒ Argon2id, sesiones HttpOnly, 2FA obligatoria para admin, RBAC en backend, TLS con Traefik.
- **Administración**: backup cifrado y restore con doble confirmación desde la propia app.
- **Despliegue**: Docker Compose con redes separadas y Makefile de operaciones.
- **Calidad**: cobertura mínima 90 % (backend y frontend), e2e con Playwright, CI con puertas bloqueantes.
- **Frontend**: React + TypeScript con lenguaje visual de Jira/Atlassian (ver nota de interpretación en SPEC-004).
