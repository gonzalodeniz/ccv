# PLAN — Plan de implementación técnico de ContaVecinos

| Campo | Valor |
|---|---|
| Release | 1 |
| Estado | Borrador para revisión |
| Versión | 0.1 |
| Fecha | 2026-07-02 |
| Fuentes | SPEC-001 a SPEC-010 (v1.0, aprobadas) + CLAUDE.md |

Este documento define **fases/hitos**, no tareas. El backlog de cada hito se
deriva en `tasks/TASKS-Hxx.md` (dentro de este mismo directorio de release),
hito a hito.

---

## 0. Riesgos y ambigüedades detectadas

Cruzando SPEC-001 a SPEC-010 se detectan los siguientes puntos. Los marcados
**[PRODUCTO]** son decisiones del propietario del proyecto y **no se resuelven
en este plan**; los marcados **[SPEC]** requieren actualizar una especificación
antes de implementar el hito afectado (regla SDD: la SPEC se corrige primero).

| # | Tipo | Descripción | SPEC afectadas | Hito bloqueado |
|---|---|---|---|---|
| A-01 | [PRODUCTO] | Nota de interpretación de "skill Jira": SPEC-004 asume lenguaje visual Atlassian, no integración con Jira Cloud. Debe ratificarse antes de construir el frontend. Además, "evaluar `@atlaskit/*` si la licencia lo permite" (SPEC-007) sigue sin decidir. | SPEC-004, SPEC-007 | H2 (shell UI) |
| A-02 | [SPEC] | **SEC-21 (RGPD: exportar datos de un usuario y anonimizar bajas) no tiene endpoint en SPEC-003.** Incumple RN-02 (toda acción de negocio tiene API). Hay que añadir el contrato (p. ej. `POST /usuarios/{id}/export`, `POST /usuarios/{id}/anonimizar`) a SPEC-003. | SPEC-003, SPEC-005 | H9 |
| A-03 | [SPEC] | **RF-60 menciona la entidad `proveedor`** ("texto libre o entidad `proveedor`") pero SPEC-002 no define tabla `proveedor` ni SPEC-003 endpoints `/proveedores`. Decidir: ¿solo texto libre (simplifica) o entidad con CRUD? | SPEC-001, SPEC-002, SPEC-003 | H8 |
| A-04 | [SPEC] | **RF-61 (alta rápida de gasto) no tiene endpoint propio** en SPEC-003. Puede resolverse como composición de frontend sobre `POST /asientos` (dos asientos en el caso "gasto devengado + pago posterior"), pero RN-02 sugiere endpoint explícito. Aclarar el contrato. | SPEC-001, SPEC-003 | H8 |
| A-05 | [PRODUCTO] | **Cuentas contables de las derramas sin especificar**: el plan de cuentas precargado (RF-15) no incluye cuentas para derramas y RF-52 solo dice "genera su asiento contable" sin indicar contra qué cuentas. Decisión contable del propietario. | SPEC-001, SPEC-002 | H7 |
| A-06 | [PRODUCTO] | **Entrega de la contraseña temporal de reseteo** (`POST /usuarios/{id}/password/reset` "envía contraseña temporal"): las variables `SMTP_*` son opcionales en SPEC-007 §6. Si no hay email configurado, ¿el admin la comunica en mano (se muestra una vez en pantalla)? ¿Qué proveedor SMTP en producción? | SPEC-003, SPEC-005, SPEC-007 | H2 |
| A-07 | [SPEC] | **Asientos generados por el sistema** (emisión de recibos, cobros, pagos de derrama) nacen directamente `confirmados` según CA-05 ("3 asientos confirmados"), pero RF-21 dice que los asientos se crean en `borrador` y se confirman explícitamente. Conviene que SPEC-001 declare la excepción explícitamente (como ya hace RN-03 con apertura/cierre). | SPEC-001, SPEC-008 | H6 |
| A-08 | [RIESGO TÉCNICO] | **Tensión Argon2id vs rendimiento**: SEC-01 exige m=64 MiB, t=3, p=4 y PERF-05 exige login p95 ≤ 800 ms en un VPS de 2 vCPU/2 GB (PERF-10 limita el stack a 1,5 GiB bajo carga). Varios logins concurrentes × 64 MiB pueden agotar RAM o incumplir p95. Mitigación: medir en H2 sobre hardware objetivo y, si no llega, proponer ajuste de parámetros vía cambio de SPEC-005 (nunca degradar en silencio). | SPEC-005, SPEC-006 | H2 / H10 |
| A-09 | [RIESGO TÉCNICO] | **Rate limiting y bloqueo con 2 workers sin Redis** (ADR-04): los contadores en memoria son por proceso, por lo que SEC-04/SEC-15 (límites por IP) no serían exactos. Opciones: contadores en PostgreSQL, middleware de Traefik, o adelantar Redis (requiere ADR nuevo). El bloqueo por usuario sí es fiable (columna `intentos_fallidos` en BD). | SPEC-005, SPEC-007 | H2 / H10 |
| A-10 | [SPEC] | **Reparto de responsabilidades backend vs `backup-runner` en el restore**: SPEC-003 sirve `POST /admin/backups/restore` desde el backend, pero SPEC-007 dice que `backup-runner` "atiende restore" con credencial de BD separada (SEC-10). El mecanismo de coordinación (volumen compartido, tabla de tareas, API interna) no está especificado. | SPEC-007, SPEC-010 | H9 |
| A-11 | [PRODUCTO] | **Visibilidad del rol `vecino`**: SPEC-003 da acceso `todos` al libro diario, mayor y resumen (transparencia de la comunidad), pero SPEC-004 §4.2 dice que el vecino ve "solo su piso y los totales". Confirmar el alcance exacto de lectura del vecino (¿ve descripciones de todos los asientos?). | SPEC-003, SPEC-004 | H4 |
| A-12 | [RIESGO TÉCNICO] | **Fixture `acequia-alta-2025`**: reproduce el libro real (86 asientos) pero SPEC-009 §4 prohíbe datos personales reales en fixtures. Hay que construirla anonimizando nombres/propietarios manteniendo los importes (los valores de CA-09 son verificables igualmente). Los ficheros fuente están en `libros-contabilidad/` (fuera de git). | SPEC-009 | H8 |
| A-13 | [RIESGO TÉCNICO] | **`weasyprint` (PDF) arrastra dependencias de sistema pesadas** (pango, cairo) que presionan el límite de imagen ≤ 300 MiB (PERF-11). Verificar en H8; alternativa: generar PDF en un stage aparte o valorar otra librería (cambio de SPEC-007). | SPEC-006, SPEC-007 | H8 |
| A-14 | [SPEC] | **SEC-25 (alertas)** define las condiciones pero no el canal de entrega (¿email?, ¿solo log con regla externa?). Sin destino definido no es verificable. | SPEC-005, SPEC-010 | H10 |
| A-15 | [MENOR] | CLAUDE.md menciona IDs `RNF-xx` pero ninguna SPEC los usa (los no funcionales usan SEC/PERF/OPS/UI/TST/DC). Sin impacto; conviene alinear CLAUDE.md. | CLAUDE.md | — |
| A-16 | [MENOR] | **Diccionario HIBP offline** (SEC-02): no se especifica fuente ni tamaño del diccionario de contraseñas comprometidas; afecta al tamaño de imagen (PERF-11). | SPEC-005 | H2 |

**Cobertura API verificada**: el resto de requisitos funcionales de SPEC-001
tiene endpoint en SPEC-003 (RF-24 → `/asientos/export`, RF-32 →
`/mayor/trimestres` + `/cuentas/{id}/extracto`, RF-53 → `/derramas/{id}/export`,
RF-71 → `/informes/resumen/export`, RF-83 → `/admin/auditoria`). Los únicos
huecos API detectados son A-02, A-03 y A-04.

---

## 1. Resumen ejecutivo

**Alcance**: implementación completa de SPEC-001 a SPEC-010 — backend FastAPI
(API-first), frontend React/TS estilo Atlassian, PostgreSQL 16 con Alembic,
despliegue Docker Compose con Traefik, backups cifrados, cobertura ≥ 90 % y
suite e2e Playwright.

**Enfoque**: *walking skeleton* primero (H0 entrega un stack desplegable con CI
completo desde la semana 1) y después hitos verticales que incluyen backend +
frontend + tests del módulo, validados contra SPEC-008/SPEC-009 antes de pasar
al siguiente. Las puertas de calidad (lint, mypy --strict, cobertura 90 %,
auditoría de dependencias) están activas desde H0 — no se "añaden tests al
final".

**Duración estimada orientativa** (1 desarrollador senior a tiempo completo,
con agentes): **12–16 semanas**. H0–H5 (núcleo contable operativo) ≈ 6–7
semanas; H6–H9 (gestión de comunidad y administración) ≈ 4–5 semanas; H10–H12
(hardening, despliegue, cierre) ≈ 2–4 semanas. Es una referencia, no un
compromiso: cada hito se re-estima al derivar su backlog.

**Supuestos**:
1. Las decisiones [PRODUCTO] de §0 se resuelven antes del hito que bloquean
   (ver columna "Hito bloqueado"); las [SPEC] implican actualizar la SPEC
   correspondiente siguiendo su tabla de versiones.
2. Un único entorno de producción (VPS 2 vCPU / 2 GB) y GitHub Actions como CI.
3. El acceso a los libros Excel reales (`libros-contabilidad/`) está disponible
   para construir la fixture anonimizada (A-12).
4. Sin Redis inicialmente (ADR-04); si A-09 obliga a introducirlo, se registra
   ADR nuevo y se anota en SPEC-007.

---

## 2. Hitos

> Convención: cada hito termina con su **criterio de completado** verificable y
> el pipeline CI en verde con cobertura ≥ 90 % sobre el código existente
> (TST-01/02, TST-11). "CA-xx (API)" = escenario automatizado a nivel de API;
> "CA-xx (e2e)" = automatizado con Playwright.

### H0 — Walking skeleton e infraestructura base

**Objetivo**: repositorio estructurado (SPEC-007 §3), stack Docker Compose de
desarrollo levantando `traefik + backend + frontend + db`, Makefile con los
objetivos de SPEC-007 §5 operativos, pipeline CI completo con todas las puertas
(aunque aún haya poco que probar), y un backend que responde `/health` y
`/health/ready` tras aplicar una migración Alembic inicial vacía.

**Por qué primero**: todo hito posterior se valida sobre esta infraestructura
(testcontainers, e2e sobre compose, puertas de cobertura). Montarla al final
multiplicaría el coste de integración.

**Cubre**: SPEC-007 §2–§6 (estructura, compose dev, Makefile, config 12-factor,
ADR-01..04 registrados), DC-01..DC-06 (variante dev), OPS-17 (logs JSON),
OPS-19 (`/health`, `/health/ready`), SEC-18 (secretos por entorno,
`.env.example`), SEC-19 (imágenes no root), SEC-26 (escaneos en CI), base de
TST-11 y del pipeline SPEC-009 §5.

**Completado cuando**: `make up` levanta el stack en < 30 s (PERF-11);
`GET /health/ready` verifica BD y migraciones; el pipeline CI ejecuta
lint → tests → cobertura → auditoría → build → e2e (con un e2e trivial de
humo) y está en verde; `make help` documenta todos los objetivos.

**Riesgos**: sobre-ingeniería inicial (mitigar: solo lo que exige SPEC-007, sin
funcionalidad); fricción Traefik en dev (mitigar: override de desarrollo con
puertos publicados, DC-05).

---

### H1 — Modelo de datos, migraciones y semillas

**Objetivo**: esquema PostgreSQL completo de SPEC-002 en migraciones Alembic
(una por cambio, con `downgrade` funcional), triggers (`updated_at`, cuadre
diferido), índices de PERF-14, restricciones (índice parcial de ejercicio
abierto, `UNIQUE` de idempotencia, CHECK de apuntes), roles de BD con mínimo
privilegio (SEC-10: sin UPDATE/DELETE en `log_auditoria`, credencial separada
para backup), semilla idempotente del plan de cuentas (RF-15) y del admin
inicial, factories de test y arranque de testcontainers.

**Por qué aquí**: es la dependencia de todo lo demás; además OPS-09
(compatibilidad de esquema en restore) y los backups exigen un modelo estable
cuanto antes.

**Cubre**: SPEC-002 completa (§2–§5, INV-01..06 en su parte declarativa),
RF-15 (semilla), RF-23 (`numeric(12,2)`), PERF-14, SEC-10, TST-05, TST-06,
base de TST-07 y de las factories (SPEC-009 §4).

**Completado cuando**: `make migrate` desde cero deja la BD íntegra;
`alembic downgrade base` funciona; tests de integración verifican cada
restricción (ejercicio abierto único, apunte debe⊕haber, recibo único por
propiedad/ejercicio/mes, `log_auditoria` append-only); semillas idempotentes
(re-ejecutar no duplica).

**Riesgos**: descubrir en hitos posteriores que el DDL necesita cambios
(mitigar: los cambios van en migraciones nuevas, nunca editando las aplicadas;
es lo esperado en SDD si se corrige antes la SPEC-002).

---

### H2 — Autenticación, usuarios, RBAC y auditoría (backend + login UI)

**Objetivo**: sesiones server-side con cookies HttpOnly (ADR-01, SEC-06),
Argon2id (SEC-01), política de contraseñas con diccionario offline (SEC-02,
A-16), 2FA TOTP con secreto cifrado y obligatoriedad para admin (SEC-03,
CA-01), bloqueo progresivo por usuario (SEC-04), anti-enumeración (SEC-05),
CSRF (SEC-07), dependencias FastAPI de RBAC reutilizables (SEC-08) y log de
auditoría activo (RF-04, SEC-24). CRUD de usuarios y reseteo (RF-02, RF-03 —
decisión A-06 necesaria). En frontend: tokens de diseño, shell de la app
(sidebar/topbar, SPEC-004 §3) y pantalla de login (§4.1).

**Por qué aquí**: SEC-08 exige RBAC "en cada endpoint"; construirlo antes que
los endpoints de negocio permite que la matriz paramétrica de roles (TST-08)
crezca con cada hito en lugar de reequiparse al final. La auditoría (SEC-24)
debe capturar las acciones de todos los hitos posteriores.

**Cubre**: RF-01..04, SEC-01..09 (SEC-04/15 con la limitación A-09 anotada),
SEC-24, endpoints SPEC-003 §3 y §4, CA-01 (API), CA-02 (matriz inicial),
PERF-05 (primera medición, A-08), SPEC-004 §4.1 y §3 (shell).

**Completado cuando**: CA-01 y CA-02 automatizados en verde; matriz
paramétrica de autorización cubriendo el 100 % de los endpoints existentes;
login desde el navegador con y sin 2FA; medición Argon2id sobre hardware
objetivo documentada (decisión A-08 si no cumple).

**Riesgos**: A-08 (Argon2id vs p95) — medir pronto; A-09 (rate limit
multi-worker) — decidir mecanismo aquí aunque el endurecimiento fino sea de
H10; A-06 bloquea el reseteo de contraseña por admin.

---

### H3 — Núcleo contable backend: ejercicios, cuentas, asientos y mayor

**Objetivo**: el corazón del sistema. Gestión de ejercicios (creación con
asiento de apertura A/ — trivial sin ejercicio previo —, unicidad de abierto,
RF-10/RF-11), plan de cuentas (RF-16, RF-17), ciclo de vida completo del
asiento (borrador → confirmado con asignación de número bajo bloqueo →
rectificación por contra-asiento; RF-20..RF-22, INV-01, RN-01, RN-03), libro
diario con filtros y paginación (RF-24, PERF-16), exportación CSV/XLSX del
diario como tarea de fondo (RF-24, PERF-17, con `BackgroundTasks` + tabla de
tareas según ADR-04), y libro mayor calculado en SQL con sus tres vistas
(RF-30..32, INV-03, PERF-15) incluido el extracto de cuenta con IDOR para
vecinos (SEC-09).

**Por qué aquí**: recibos, cobros, derramas, cierre e informes son *productores
o consumidores de asientos*; sin este núcleo ninguno puede existir. El cierre
de ejercicio (RF-12) se pospone a H5 para que este hito no dependa de tener dos
ejercicios funcionales.

**Cubre**: RF-10, RF-11 (caso sin ejercicio previo), RF-15..17, RF-20..24,
RF-30..32, RN-01, RN-03, INV-01..03, endpoints SPEC-003 §5 (salvo
cerrar/reabrir), §6, §7, §8 (mayor y extracto), SEC-09 (extractos), PERF-13,
PERF-15, PERF-16, tests de dominio con Hypothesis (SPEC-009 §3.1: cuadre).

**Completado cuando**: CA-03 y CA-04 (API) en verde; property-based test de
cuadre (confirmar ⇔ cuadra) pasando; test anti-N+1 (TST-10) en los listados;
export CSV/XLSX con contenido verificado; el mayor de la fixture parcial
coincide con el cálculo manual.

**Riesgos**: concurrencia en la numeración secuencial (mitigar: secuencia por
ejercicio con bloqueo, test de carrera específico); redondeos `Decimal`
(mitigar: Hypothesis + casos de 0,01 exigidos por SPEC-009).

---

### H4 — Frontend contable: diario, mayor y editor de asientos

**Objetivo**: pantallas de libro diario (SPEC-004 §4.3, con editor modal de
asientos, autocompletado de cuentas y **pie de cuadre en vivo**) y libro mayor
(§4.4, tabs con/sin cierre y por trimestres, panel lateral de extracto), sobre
el shell de H2. Primeros e2e Playwright de flujo completo.

**Por qué aquí**: valida el contrato de SPEC-003 con un consumidor real antes
de construir más API encima, y produce la primera demo utilizable (crear y
confirmar asientos reales desde el navegador).

**Cubre**: SPEC-004 §4.3, §4.4, §5 (componentes transversales: toasts,
modales, estados vacíos, skeletons, errores Problem Details con `trace_id`),
UI-01..04, PERF-04, PERF-18, CA-03 (e2e), CA-04 (e2e), CA-12 (escenario de
descuadre en vivo), decisión A-01/A-11 aplicadas.

**Completado cuando**: e2e SPEC-009 §3.5 flujo 2 (crear borrador → descuadre
en vivo → cuadrar → confirmar → verlo en diario y mayor) en verde; axe-core sin
violaciones críticas en diario y mayor; bundle inicial ≤ 300 KiB gzip.

**Riesgos**: A-01 (decisión @atlaskit vs componentes propios) cambia el coste
del hito; densidad de la tabla contable con edición en grid es el componente
más complejo del frontend (mitigar: prototipo temprano del editor).

---

### H5 — Ciclo de ejercicio: cierre, reapertura y apertura con arrastre

**Objetivo**: cierre de ejercicio con asientos R/ (regularización a 129) y C/
(RF-12), bloqueo total del ejercicio cerrado (INV-02), reapertura controlada y
auditada (RF-13), y apertura del ejercicio siguiente con arrastre de saldos
(RF-11 completo). UI: acciones en Administración/Ejercicios, selector de
ejercicio en topbar con banner "Solo lectura" (SPEC-004 §3).

**Por qué aquí**: necesita el núcleo de H3 (asientos, mayor para calcular
saldos de cierre) y es prerrequisito de los informes anuales comparables (H8)
y del escenario CA-08.

**Cubre**: RF-11 (arrastre), RF-12, RF-13, INV-02, endpoints
`/ejercicios/{id}/cerrar|reabrir`, SEC-24/SEC-25 (auditoría/alerta de
reapertura), CA-08 (API y e2e), CA-12 (banner solo lectura, e2e).

**Completado cuando**: CA-08 completo en verde (incluido el arrastre A/1 del
ejercicio siguiente); todo intento de escritura contable en ejercicio cerrado
devuelve 422 (test paramétrico sobre todos los endpoints de escritura).

**Riesgos**: la lógica de regularización es el algoritmo contable más delicado
(mitigar: tests de dominio ~100 % según TST-04, validación con los números
reales del libro 2025: resultado 693,65).

---

### H6 — Propiedades, recibos y cobros

**Objetivo**: gestión de propiedades con cuentas vinculadas 430.xx/720.xx
(RF-40), emisión idempotente de recibos mensuales (RF-41, INV-04,
`Idempotency-Key`), registro de cobros agrupando meses (RF-42), estado de
cuenta por piso (RF-43) con IDOR (SEC-09), y sus pantallas (SPEC-004 §4.5:
emisión con vista previa, cobro con selección de recibos, timeline).

**Por qué aquí**: es el primer módulo "generador automático de asientos"
(depende de H3/H5) y el de mayor valor para el usuario final. Requiere la
decisión A-07 (asientos del sistema auto-confirmados).

**Cubre**: RF-40..43, INV-04, endpoints SPEC-003 §9, CA-05 (API), CA-06 (API),
e2e SPEC-009 §3.5 flujo 3, SPEC-004 §4.5, SEC-09 ampliado (recibos y estado de
cuenta).

**Completado cuando**: CA-05 y CA-06 en verde (API y e2e); doble emisión del
mismo mes/piso devuelve 409 sin efectos; estado de cuenta del piso a 0 tras
cobro agrupado; vecino recibe 403 sobre pisos ajenos (CA-02 ampliado).

**Riesgos**: A-07 pendiente de aclarar en SPEC-001; transaccionalidad de la
emisión multi-piso (mitigar: una transacción por caso de uso, SPEC-007 §2, con
test de fallo parcial).

---

### H7 — Derramas

**Objetivo**: derramas con partícipes de parte fija y calendario de pagos
(RF-50), validación Σpartes = total (RF-51, INV-05), pagos que generan asiento
y actualizan pendiente (RF-52), cierre de derrama, informe exportable (RF-53) y
UI de matriz partícipes × pagos (SPEC-004 §4.6).

**Por qué aquí**: mismo patrón que H6 (generador de asientos) pero con reparto
propio; requiere la decisión contable A-05 antes de empezar.

**Cubre**: RF-50..53, INV-05, endpoints SPEC-003 §10, CA-07 (API y e2e, flujo
4 de SPEC-009 §3.5), SPEC-004 §4.6, tests de dominio de reparto (SPEC-009
§3.1).

**Completado cuando**: CA-07 en verde con los importes reales de la derrama del
libro de referencia (21.377,02 €; pendiente de Sari 3.055,24 € tras Pago 1);
exceso de pago sobre la parte rechazado (INV-05); export CSV/XLSX verificado.

**Riesgos**: A-05 bloquea el inicio; aritmética de repartos con `Decimal`
(mitigar: property-based sobre Σpagos ≤ parte).

---

### H8 — Gastos, informes, dashboard y exportaciones completas

**Objetivo**: alta rápida de gastos (RF-60/RF-61, según decisiones A-03/A-04),
resumen anual replicando la hoja "Resumen" del libro (RF-70), exportaciones
CSV/XLSX/PDF (RF-71, PERF-06, A-13), dashboard por rol (RF-72) y pantallas
SPEC-004 §4.2 y §4.7. Construcción de la **fixture canónica
`acequia-alta-2025`** completa y anonimizada (TST-07, A-12), que pasa a ser la
semilla de `make seed`.

**Por qué aquí**: el resumen y el dashboard agregan datos de *todos* los
módulos anteriores (asientos, recibos, derramas, cierre); la fixture completa
solo puede cargarse cuando existen todas las entidades.

**Cubre**: RF-60, RF-61, RF-70..72, PERF-06, PERF-17 (exportaciones en fondo),
endpoints SPEC-003 §8 (informes y dashboard), CA-09 (API), e2e de dashboard,
SPEC-004 §4.2/§4.7, TST-07.

**Completado cuando**: CA-09 en verde — el resumen de la fixture devuelve
exactamente saldo inicial 672,93, ingresos 1.200,00, gastos 506,35, saldo final
del periodo 693,65 y acumulado 1.366,58; PDF/XLSX/CSV generados y verificados;
dashboard del vecino restringido a su piso (A-11).

**Riesgos**: A-03/A-04 (contrato de gastos) y A-13 (weasyprint) pendientes;
discrepancias entre el Excel real y el modelo al construir la fixture — es el
mejor test de validación del dominio, pero puede destapar cambios de SPEC
(tratarlos por el cauce SDD).

---

### H9 — Administración: backups, restore, auditoría y RGPD

**Objetivo**: backups cifrados `age` con manifiesto y SHA-256 (OPS-01..03),
creación manual asíncrona y por CLI (RF-80, OPS-04), backups programados con
retención 7d/4s/12m en `backup-runner` (OPS-05..07), restauración completa con
doble confirmación, verificación de esquema, backup `pre-restore` automático,
modo mantenimiento y rollback ante fallo (RF-81, OPS-08..12, SEC-16),
restauración por CLI (OPS-13), historial (RF-82), UI de administración
(SPEC-004 §4.8), consulta de auditoría (RF-83) y derechos RGPD (SEC-21, tras
resolver A-02).

**Por qué aquí**: exige modelo de datos estable y toca todas las tablas; el
modo mantenimiento (OPS-11) interactúa con sesiones (H2). Es el hito de mayor
riesgo operativo, por eso va antes del hardening final pero después de que el
dominio esté completo.

**Cubre**: RF-80..83, OPS-01..13, SEC-16, SEC-21..23 (parte aplicativa),
endpoints SPEC-003 §11, CA-10 (API y e2e, flujo 6), SPEC-004 §4.8, PERF-07,
PERF-08.

**Completado cuando**: CA-10 completo en verde, incluido el ciclo
backup → mutación → restore sin pérdida y el rechazo de fichero corrupto sin
tocar la BD; backup programado observable en el historial; restore por CLI
documentado y probado; decisión A-10 implementada.

**Riesgos**: A-02 y A-10 pendientes; el restore es la operación más peligrosa
del sistema (mitigar: e2e sobre stack efímero en cada pipeline, nunca "se
probará en producción").

---

### H10 — Hardening de seguridad y verificación de rendimiento

**Objetivo**: cierre transversal de seguridad — CSP estricta y cabeceras
(SEC-12/13), Swagger fuera de producción (SEC-14), rate limiting global
definitivo (SEC-15, resolviendo A-09), alertas (SEC-25, tras A-14), revisión
SEC-11 (validación Pydantic estricta en todos los esquemas) — y verificación
de rendimiento: fixture ampliada a 10.000 asientos, prueba de carga k6
(TST-09, PERF-01..03, PERF-09), presupuestos de recursos (PERF-10..11) y
`EXPLAIN` de las consultas de informes (PERF-14).

**Por qué aquí**: muchos SEC/PERF se implementan en su hito natural (H2, H3…),
pero la *verificación integral* solo tiene sentido con el sistema completo; el
job nocturno de SPEC-009 §5 queda operativo aquí.

**Cubre**: SEC-11..15, SEC-25, SEC-27 (verificación integral), PERF-01..03,
PERF-09..11, TST-09, TST-10 (repaso), CA-11 (API), e2e accesibilidad axe-core
en las 6 pantallas (UI-04, flujo 7), schemathesis (SPEC-009 §3.2).

**Completado cuando**: CA-11 en verde; k6 sobre stack de producción local con
10.000 asientos cumple PERF-01..03 y PERF-09; `make audit` sin críticos; sin
violaciones axe críticas; job nocturno configurado con comparación de p95
(SPEC-009 §6).

**Riesgos**: incumplimientos de PERF descubiertos tarde (mitigado: PERF-13/15/16
y TST-10 se exigen desde H3, aquí solo debería ajustarse fino); A-08 revisitado
con datos reales.

---

### H11 — Despliegue en producción y documentación operativa

**Objetivo**: compose de producción (DC-05 prod: SEC-14, SEC-17, sin puertos
de BD publicados), Traefik con Let's Encrypt y TLS ≥ 1.2 (SEC-17),
procedimiento de release y rollback (OPS-14..16, backup pre-release,
`CHANGELOG.md`, SemVer), y el runbook exigido por SPEC-010 §4: instalación
desde cero, rotación de secretos (SEC-18), recuperación de desastre
(RTO ≤ 4 h / RPO ≤ 24 h), restauración manual, copia externa del volumen de
backups (OPS-06) y documentación RGPD (SEC-20, SEC-22).

**Por qué aquí**: necesita el sistema completo y endurecido; el despliegue
real valida DC-01..06 en condiciones de producción.

**Cubre**: OPS-06, OPS-14..16, SEC-17, SEC-18 (rotación), SEC-20, SEC-22,
SEC-23 (documentación), DC-01..06 (variante prod), PERF-11 (verificación
final), SPEC-010 §4 completo.

**Completado cuando**: despliegue desde cero en un VPS limpio siguiendo solo el
runbook, con TLS válido, healthchecks verdes y primer admin creado; ensayo de
rollback y de recuperación de desastre ejecutados al menos una vez.

**Riesgos**: diferencias dev/prod no detectadas antes (mitigar: los e2e de CI
corren sobre el compose de producción local desde H10).

---

### H12 — Cierre de calidad y verificación de trazabilidad

**Objetivo**: verificación final de la Definition of Done global — cobertura
≥ 90 % backend y frontend sin exclusiones injustificadas (TST-01..03, TST-04 en
módulos de dominio ~100 %), los 12 CA de SPEC-008 automatizados y en verde,
cuarentena de flaky a cero (TST-12), y **auditoría de trazabilidad**: recorrer
la matriz de §3 confirmando que cada ID de requisito tiene código y test que lo
referencian, actualizando este PLAN con el resultado.

**Por qué al final**: no introduce funcionalidad; es la puerta de salida que
exige CLAUDE.md (Definition of Done) sobre el conjunto.

**Cubre**: TST-01..04, TST-12, CA-01..12 (verificación integral), cierre de la
matriz de trazabilidad.

**Completado cuando**: pipeline completo (incluido nocturno) en verde; informe
de trazabilidad sin requisitos huérfanos; propietario del proyecto firma la
release 1.0.

**Riesgos**: descubrir requisitos sin cubrir (mitigado por la matriz de §3
mantenida hito a hito, no reconstruida al final).

---

## 3. Matriz de trazabilidad hito ↔ requisitos

> Se listan los IDs en el hito donde se **completan y verifican**. Los
> transversales que se ejercitan en varios hitos aparecen en el primero que los
> implementa, con "(+verif. Hxx)" si su verificación integral es posterior.

| Hito | RF / RN / INV | SEC | PERF | OPS / DC | CA | TST / UI |
|---|---|---|---|---|---|---|
| H0 | — | SEC-18, SEC-19, SEC-26 | PERF-11 (parcial) | DC-01..06 (dev), OPS-17, OPS-19 | — | TST-11 (pipeline) |
| H1 | RF-15 (semilla), RF-23; INV declarativos | SEC-10 | PERF-14 | — | — | TST-05, TST-06 |
| H2 | RF-01..04 | SEC-01..09 (+verif. H10), SEC-24 | PERF-05 | — | CA-01, CA-02 | TST-08 (matriz roles), SPEC-004 §4.1 |
| H3 | RF-10, RF-11 (parcial), RF-16, RF-17, RF-20..24, RF-30..32, RN-01, RN-03, INV-01, INV-03 | SEC-09 (extractos) | PERF-13, PERF-15, PERF-16, PERF-17 (parcial) | — | CA-03, CA-04 (API) | TST-10 |
| H4 | RN-04 (formatos UI) | — | PERF-04, PERF-18 | — | CA-03/04 (e2e), CA-12 (descuadre) | UI-01..04 (+verif. H10) |
| H5 | RF-11 (arrastre), RF-12, RF-13, INV-02 | SEC-25 (reapertura) | — | — | CA-08, CA-12 (solo lectura) | — |
| H6 | RF-40..43, INV-04, RN-02 (verif. módulo) | SEC-09 (recibos) | — | — | CA-05, CA-06 | — |
| H7 | RF-50..53, INV-05 | — | — | — | CA-07 | — |
| H8 | RF-60, RF-61, RF-70..72 | — | PERF-06, PERF-17 | — | CA-09 | TST-07 (fixture) |
| H9 | RF-80..83 | SEC-16, SEC-21..23 (aplicativo) | PERF-07, PERF-08 | OPS-01..13 | CA-10 | — |
| H10 | — | SEC-11..15, SEC-25 (alertas), SEC-27 | PERF-01..03, PERF-09, PERF-10 | — | CA-11 | TST-09; UI-04 (axe) |
| H11 | — | SEC-17, SEC-18 (rotación), SEC-20, SEC-22, SEC-23 (doc) | PERF-11 (final) | OPS-06, OPS-14..16, DC (prod) | — | — |
| H12 | INV-06 (verif.) | — | — | — | CA-01..12 (integral) | TST-01..04, TST-12 |

**Requisitos que no encajan limpiamente en un hito** (se gestionan como proceso
o requieren decisión previa):

| ID | Situación |
|---|---|
| SEC-21 | Sin contrato API (A-02): bloqueado hasta actualizar SPEC-003; planificado en H9. |
| SEC-28 | Parches críticos < 7 días: **proceso continuo**, no hito; se activa con SEC-26 en H0. |
| RF-60/61 | Alcance de `proveedor` y endpoint de gasto sin definir (A-03/A-04); planificados en H8 condicionados a la decisión. |
| TST-11, TST-12 | Reglas de proceso vigentes desde H0, verificadas en H12. |
| OPS-16 | SemVer/CHANGELOG: convención activa desde H0, formalizada en H11. |
| RN-02 | Transversal: se verifica módulo a módulo (todo lo que la UI hace pasa por la API) y de forma integral en H12. |
| ADR-01..04 | Se registran en H0; ADR-04 puede requerir revisión en H2/H10 (A-09). |

Con las decisiones de §0 resueltas, la cobertura del plan sobre SPEC-001..010
es del 100 % de los IDs enumerados.

---

## 4. Estrategia de entrega

**Walking skeleton temprano**: H0 produce un stack desplegable extremo a
extremo (Traefik → frontend → API → BD) con CI completo. Desde ese momento,
*todo hito termina con el sistema desplegable*: no existen ramas largas sin
integrar ni "fase de integración" final.

**Hitos demostrables de forma independiente**:

| Demo | Tras | Qué se puede enseñar al propietario |
|---|---|---|
| D1 | H2 | Login real con 2FA, gestión de usuarios, auditoría de accesos. |
| D2 | H4 | Contabilidad usable: crear, cuadrar y confirmar asientos; diario y mayor navegables. **Primer producto mínimo interno.** |
| D3 | H6 | Ciclo mensual completo de la comunidad: emitir recibos, registrar cobros, estado de cuenta por piso. **Candidato a uso real en paralelo con el Excel.** |
| D4 | H8 | Paridad funcional con el libro Excel (resumen anual idéntico sobre la fixture 2025). |
| D5 | H9 | Autonomía operativa: backup/restore desde la propia app. |
| D6 | H11 | Producción real en Internet con TLS. |

**Validación por hito (puerta de paso al siguiente)**:
1. Los escenarios de SPEC-008 asignados al hito están automatizados (API y/o
   e2e según SPEC-009) y en verde — no basta la comprobación manual.
2. Pipeline CI completo en verde, cobertura ≥ 90 % sobre el código existente
   (TST-01/02); la cobertura nunca se aplaza "para el hito de calidad".
3. La matriz de roles (TST-08) se amplía con los endpoints nuevos del hito.
4. Revisión de trazabilidad del hito: cada ID cubierto tiene código, test y
   commits que lo referencian (convención de CLAUDE.md).
5. Si el hito destapó un conflicto con una SPEC, la SPEC se actualizó primero
   (tabla de versiones + dependencias) antes de dar el hito por cerrado.

**Uso real anticipado**: a partir de D3 la comunidad puede introducir datos
reales en un entorno de pre-producción, en paralelo con el Excel; la
comparación mensual Excel↔app es la mejor prueba de aceptación viva hasta la
1.0 (y alimenta la fixture de regresión).

---

## 5. Puntos de decisión pendientes

Resumen operativo de §0, ordenado por el hito que bloquean:

| # | Decisión | Quién | Necesaria antes de |
|---|---|---|---|
| 1 | Ratificar interpretación "skill Jira" y decidir `@atlaskit/*` vs componentes propios (licencia) — A-01 | Propietario | H2 (shell UI) |
| 2 | Canal de entrega de contraseñas temporales y proveedor SMTP (¿o entrega manual por el admin?) — A-06 | Propietario | H2 |
| 3 | Fuente y tamaño del diccionario de contraseñas comprometidas — A-16 | Técnica (proponer) + visto bueno | H2 |
| 4 | Mecanismo de rate limiting compartido sin Redis, o ADR nuevo introduciéndolo — A-09 | Técnica + ADR | H2 (base), H10 (final) |
| 5 | Parámetros Argon2id si la medición en hardware objetivo incumple PERF-05 — A-08 | Propietario (cambia SPEC-005) | H2 |
| 6 | Confirmar visibilidad de datos contables para el rol `vecino` — A-11 | Propietario | H4 |
| 7 | Excepción explícita en SPEC-001 para asientos generados por el sistema — A-07 | Propietario (cambio menor de SPEC) | H6 |
| 8 | Cuentas contables del circuito de derramas — A-05 | Propietario | H7 |
| 9 | Alcance de la entidad `proveedor` y contrato del alta rápida de gasto — A-03, A-04 | Propietario + actualización SPEC-002/003 | H8 |
| 10 | Autorización para fixture anonimizada a partir del libro real — A-12 | Propietario | H8 |
| 11 | Librería PDF si weasyprint rompe PERF-11 — A-13 | Técnica (cambia SPEC-007) | H8 |
| 12 | Contrato API de derechos RGPD (export/anonimización) — A-02 | Propietario + actualización SPEC-003 | H9 |
| 13 | Responsable de ejecutar el restore (backend vs backup-runner) y mecanismo de coordinación — A-10 | Técnica + actualización SPEC-007/010 | H9 |
| 14 | Canal de entrega de alertas de seguridad — A-14 | Propietario | H10 |

---

*Próximo paso del ciclo SDD: revisar y aprobar este plan (y resolver las
decisiones que bloquean H0–H2); después, derivar el backlog de tareas del
primer hito en una sesión dedicada.*
