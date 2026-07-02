# SPEC-010 — Operaciones: copias de seguridad, restauración y despliegue

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-005, SPEC-007 |

## 1. Copias de seguridad

### 1.1 Contenido y formato

- **OPS-01** Una copia = `pg_dump` en formato **custom** (`-Fc`, comprimido) +
  fichero `manifest.json` con: versión de la app, versión de esquema (revisión
  Alembic), fecha, tamaño, SHA-256 del dump y usuario que la creó.
- **OPS-02** El conjunto se empaqueta y **cifra** con `age` (o AES-256-GCM
  equivalente) usando `BACKUP_PASSPHRASE`. El fichero descargable nunca viaja ni
  se almacena en claro: `contavecinos_backup_YYYYMMDD_HHMMSS.age`.
- **OPS-03** SHA-256 del fichero final registrado en la tabla `backup` y
  verificado en cada descarga y antes de cada restauración.

### 1.2 Creación (RF-80)

- **OPS-04** Manual desde UI/API (`POST /admin/backups`, solo admin con 2FA),
  asíncrona (`202` + task id). También por CLI: `make backup`.
- **OPS-05** Programada: el servicio `backup-runner` ejecuta una copia **diaria**
  (hora configurable) con retención **7 diarias + 4 semanales + 12 mensuales**
  (rotación automática dentro del volumen `backups`).
- **OPS-06** El volumen `backups` es local al host; la SPEC exige documentar en el
  runbook la copia externa (rclone/rsync a otro destino) — fuera del alcance de la app.
- **OPS-07** Fallo de backup programado ⇒ log de error + entrada `resultado='error'`
  visible en el historial y alerta (SEC-25).

### 1.3 Restauración (RF-81)

Procedimiento obligatorio, en este orden:

1. **OPS-08** El admin sube el fichero `.age` + campo `confirmacion="RESTAURAR"`.
2. **OPS-09** Verificaciones previas (sin tocar la BD): descifrado correcto,
   SHA-256 coincide con el manifiesto, y **compatibilidad de esquema**: la
   revisión Alembic del backup debe ser ≤ la actual; si es anterior, tras
   restaurar se aplican las migraciones pendientes; si es posterior, se rechaza (422).
3. **OPS-10** Se crea automáticamente un backup `pre-restore` del estado actual.
4. **OPS-11** La app entra en **modo mantenimiento** (banner + API en 503 salvo
   admin), se cierran las sesiones activas, se ejecuta `pg_restore` en BD, se
   aplican migraciones si procede y se verifica integridad básica (conteos,
   invariante de cuadre por muestreo).
5. **OPS-12** Registro en auditoría y en `backup` (tipo, usuario, resultado);
   salida del modo mantenimiento. Si algo falla, se restaura el `pre-restore`
   automáticamente y se informa del error.

- **OPS-13** Restauración también posible por CLI (`make restore f=...`) para
  recuperación de desastre cuando la UI no esté disponible.

## 2. Despliegue

- **OPS-14** Despliegue con Docker Compose (SPEC-007 §4) en un único host.
  Procedimiento de release: `git pull` de tag → `make build` → `make migrate` →
  `make prod-up` (rolling del servicio backend con healthcheck).
- **OPS-15** Rollback: volver al tag anterior + `make prod-up`; si la release
  incluía migración con `downgrade` no trivial, restaurar el backup `pre-release`
  (obligatorio crear uno antes de cada release con migraciones).
- **OPS-16** Estrategia de versionado: SemVer; `CHANGELOG.md` obligatorio.

## 3. Observabilidad

- **OPS-17** Logs JSON estructurados a stdout (recolectables por el host);
  nivel INFO en prod; nunca datos sensibles (contraseñas, tokens, cookies) en logs.
- **OPS-18** Instrumentación OpenTelemetry (trazas y métricas) exportable por OTLP;
  desactivable por configuración. Métricas mínimas: latencia por endpoint,
  errores 5xx, logins fallidos, duración de backups.
- **OPS-19** Endpoints `/health` (liveness) y `/health/ready` (readiness: BD
  accesible y migraciones al día) según SPEC-003 §11.

## 4. Runbook mínimo (documentos exigidos junto al código)

- Instalación desde cero en un VPS (requisitos, DNS, `.env`, primer admin).
- Rotación de secretos (`SECRET_KEY`, `BACKUP_PASSPHRASE`, credenciales BD).
- Recuperación de desastre: host nuevo + último backup externo → servicio operativo
  (**RTO objetivo ≤ 4 h, RPO ≤ 24 h**, acorde a OPS-05).
- Procedimiento de restauración manual (OPS-13) paso a paso.
