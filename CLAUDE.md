# CLAUDE.md — ContaVecinos

Guía de trabajo específica de este proyecto para Claude Code. Las reglas
generales de comportamiento del agente (idioma, rol, principios de
implementación, seguridad, flujo de trabajo, pruebas, alcance, diagnóstico,
documentación y uso de herramientas) están en `AGENTS.md` y aplican siempre.
Si ambas entran en conflicto, aplica la más específica para la tarea actual.

## Proyecto

**ContaVecinos** — Aplicación web de contabilidad para comunidades de vecinos
pequeñas y autogestionadas (caso de referencia: CDAD PROP EDF. ACEQUIA ALTA 10,
3 pisos, contabilidad por partida doble simplificada). El alcance se deriva del
análisis de los libros reales en `libros-contabilidad/` (no versionados en git).

**Estado actual**: fase de especificación. No existe todavía plan de
implementación, backlog de tareas ni código. El siguiente paso del ciclo SDD es
derivar el plan de implementación a partir de las SPEC existentes.

## Metodología SDD (Spec-Driven Development)

Este proyecto sigue SDD: ninguna línea de código se escribe sin una
especificación aprobada que la respalde.

1. **SPEC primero**: toda funcionalidad nace en un fichero `specs/SPEC-XXX-*.md`.
2. **Trazabilidad**: cada requisito tiene un ID único (`RF-xx`, `RNF-xx`, `SEC-xx`,
   `PERF-xx`, `CA-xx`). El código, los tests y los commits referencian esos IDs.
3. **Fuente de verdad**: si el código y la SPEC discrepan, gana la SPEC. Si la
   SPEC está mal, se corrige la SPEC primero (con revisión) y luego el código.
4. **Cambios**: modificar una SPEC requiere actualizar la tabla de versiones del
   fichero y anotar el impacto sobre otras SPEC (sección "Dependencias").
5. **Definition of Done**: código + tests (≥90 % cobertura, ver SPEC-009) +
   documentación de API actualizada + criterios de aceptación (SPEC-008) en verde.

## Índice de especificaciones

| Fichero | Contenido |
|---|---|
| `specs/SPEC-001-funcional.md` | Requisitos funcionales (RF) y casos de uso |
| `specs/SPEC-002-dominio.md` | Modelo de dominio y de datos (PostgreSQL) |
| `specs/SPEC-003-contrato-api.md` | Contrato REST (endpoints, esquemas, errores) |
| `specs/SPEC-004-visual-ui.md` | Especificación visual/UX (estilo Jira/Atlassian) |
| `specs/SPEC-005-seguridad.md` | Autenticación, autorización, hardening (SEC) |
| `specs/SPEC-006-rendimiento.md` | Requisitos de rendimiento (PERF) |
| `specs/SPEC-007-tecnico.md` | Stack, arquitectura, Docker Compose, Makefile |
| `specs/SPEC-008-aceptacion.md` | Criterios de aceptación (Gherkin) |
| `specs/SPEC-009-pruebas.md` | Estrategia de tests y cobertura ≥90 % |
| `specs/SPEC-010-operaciones.md` | Backup/restore, despliegue, observabilidad |

## Estructura documental SDD

La documentación de ingeniería sigue la cadena **SPEC → PLAN → TASKS**:

```
specs/                        # QUÉ: fuente de verdad normativa, transversal a releases
  SPEC-001..SPEC-010
releases/                     # Un directorio por release
  release-1/
    PLAN.md                   # CUÁNDO/EN QUÉ ORDEN: hitos H0..Hxx, matriz de
                              # trazabilidad y puntos de decisión de la release
    tasks/
      TASKS-H0.md             # CÓMO: backlog de tareas de un hito (uno por hito)
docs/                         # Documentación no normativa (ADR en docs/adr/, runbook…)
```

Reglas de la cadena:

1. Un `PLAN.md` por release en `releases/release-N/`; un `TASKS-Hxx.md` por
   hito en `releases/release-N/tasks/`. Ambos llevan cabecera con `Release`,
   `Estado` y `Fecha`.
2. Ni el PLAN ni un TASKS pueden introducir requisitos que no existan en una
   SPEC: si falta información, se crea una tarea "aclarar/actualizar SPEC-xxx"
   (nunca se asume una solución).
3. Un TASKS no puede reordenar ni redefinir hitos: eso exige actualizar antes
   el PLAN de su release, y un cambio de alcance exige actualizar antes la SPEC.
4. Estados: las SPEC se aprueban antes de derivar el PLAN; el PLAN se aprueba
   antes de derivar los TASKS; un TASKS se aprueba antes de implementar.

Documento activo actual: `releases/release-1/PLAN.md` (H0–H12) con el backlog
`releases/release-1/tasks/TASKS-H0.md` pendiente de aprobación.

## Decisiones clave del stack (resumen, ver SPEC-007)

- **Backend**: Python 3.12 + FastAPI. API-first: toda acción de negocio expone
  un endpoint REST (SPEC-003); no hay lógica de negocio accesible solo desde la UI.
- **Base de datos**: PostgreSQL 16 con migraciones **Alembic**. Prohibido
  `create_all` en producción. Importes en `numeric(12,2)`, nunca float.
- **Frontend**: React + TypeScript, lenguaje visual estilo Jira/Atlassian
  (SPEC-004).
- **Seguridad**: Argon2id, sesiones HttpOnly, 2FA obligatoria para admin, RBAC
  en backend, TLS con Traefik (SPEC-005).
- **Despliegue**: Docker Compose con redes separadas y Makefile de operaciones
  (SPEC-010).
- **Calidad**: cobertura mínima 90 % (backend y frontend), e2e con Playwright,
  CI con puertas bloqueantes (SPEC-009).

## Reglas específicas de este proyecto

- Responder y documentar **siempre en español**. Código e identificadores en inglés.
- No introducir dependencias nuevas sin anotarlo en SPEC-007.
- No debilitar controles de SPEC-005 (seguridad) ni umbrales de SPEC-009
  (cobertura) sin aprobación explícita del propietario del proyecto.
- Los asientos contables confirmados son **inmutables** (RF-22): nunca
  implementar UPDATE/DELETE físico sobre ellos.
- No versionar en git el contenido de `libros-contabilidad/` (datos reales de
  la comunidad, ver `.gitignore`).

## Convenciones

- Commits: `tipo(ámbito): descripción [RF-xx]` (ej.: `feat(asientos): validación de cuadre [RF-20]`).
- Ramas: `feature/RF-xx-descripcion`, `fix/BUG-xx`.
- Formato: `ruff` + `ruff format`. Tipado estricto con `mypy --strict`.
