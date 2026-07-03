# Architecture Decision Records (ADR)

Registro de decisiones de arquitectura de ContaVecinos. Cada ADR es
inmutable una vez aceptado: si una decisión cambia, se crea un ADR nuevo que
**sustituye** al anterior (y el viejo pasa a estado "Sustituido por ADR-xx").

Las decisiones aquí registradas están resumidas normativamente en
`specs/SPEC-007-tecnico.md` §7; ante discrepancia, gana la SPEC (regla SDD).

| ADR | Título | Estado |
|---|---|---|
| [ADR-01](ADR-01-sesiones-server-side.md) | Sesiones server-side en lugar de JWT | Aceptado |
| [ADR-02](ADR-02-postgresql-desde-el-inicio.md) | PostgreSQL desde el inicio | Aceptado |
| [ADR-03](ADR-03-monorepo.md) | Monorepo backend + frontend | Aceptado |
| [ADR-04](ADR-04-sin-redis-inicialmente.md) | Sin Redis inicialmente | Aceptado |

## Convención

- Fichero: `ADR-XX-slug.md`. Secciones: Estado · Contexto · Decisión ·
  Consecuencias · Referencias.
- Estados: `Propuesto` → `Aceptado` → (`Sustituido por ADR-xx` | `Retirado`).
- Un ADR nuevo que afecte al stack exige actualizar SPEC-007 §7 (tabla de
  versiones incluida) en el mismo cambio.
