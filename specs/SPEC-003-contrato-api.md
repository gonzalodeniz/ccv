# SPEC-003 — Contrato de API REST

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-001, SPEC-002, SPEC-005 |

## 1. Principios del contrato

- **API-first**: toda acción de negocio (RN-02) tiene endpoint REST. El frontend
  consume exclusivamente esta API; no existen rutas "privadas" de UI.
- Base path: `/api/v1`. Versionado por path; cambios incompatibles ⇒ `/api/v2`.
- Formato: JSON UTF-8. Fechas ISO-8601 (`YYYY-MM-DD`), timestamps con zona.
  Importes como **string decimal** (`"25.00"`) para evitar pérdida de precisión.
- Especificación **OpenAPI 3.1** generada por FastAPI y publicada en
  `/api/v1/openapi.json` (Swagger UI solo en entorno no productivo, SEC-14).
- Paginación: `?page=1&size=50` (máx. 200); respuesta con `items`, `total`, `page`, `size`.
- Idempotencia: los POST de emisión de recibos y backups aceptan cabecera
  `Idempotency-Key`; misma clave ⇒ misma respuesta.

## 2. Formato de error (RFC 9457 — Problem Details)

```json
{
  "type": "https://contavecinos/errores/asiento-descuadrado",
  "title": "El asiento no cuadra",
  "status": 422,
  "detail": "Debe (100.00) ≠ Haber (95.00)",
  "instance": "/api/v1/asientos/8f1c…",
  "trace_id": "abc123"
}
```

Códigos: `400` petición malformada, `401` no autenticado, `403` sin permiso,
`404` no existe, `409` conflicto (duplicado/idempotencia), `422` regla de negocio,
`423` cuenta bloqueada, `429` rate limit, `500` error interno (sin detalles internos).

## 3. Autenticación (detalle en SPEC-005)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| POST | `/auth/login` | público | Email + contraseña (+ código TOTP si activo). Devuelve cookie de sesión `HttpOnly` + token CSRF. |
| POST | `/auth/logout` | autenticado | Invalida la sesión. |
| POST | `/auth/refresh` | autenticado | Renueva sesión (rotación). |
| GET | `/auth/me` | autenticado | Usuario actual y permisos. |
| POST | `/auth/password/change` | autenticado | Cambio de contraseña propia (RF-03). |
| POST | `/auth/2fa/enable` / `verify` / `disable` | autenticado | Gestión TOTP. |

## 4. Usuarios (RF-02, RF-03)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/usuarios` | admin | Listar (filtros: rol, activo, texto). |
| POST | `/usuarios` | admin | Crear usuario. |
| GET | `/usuarios/{id}` | admin | Detalle. |
| PATCH | `/usuarios/{id}` | admin | Editar nombre/rol/activo. |
| POST | `/usuarios/{id}/password/reset` | admin | Forzar reseteo (envía contraseña temporal de un solo uso). |

## 5. Ejercicios (RF-10..13)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/ejercicios` | todos | Listar ejercicios. |
| POST | `/ejercicios` | admin | Crear ejercicio (genera asiento de apertura, RF-11). |
| GET | `/ejercicios/{id}` | todos | Detalle y estado. |
| POST | `/ejercicios/{id}/cerrar` | admin | Regularización + cierre (RF-12). |
| POST | `/ejercicios/{id}/reabrir` | admin | Reapertura controlada (RF-13). |

## 6. Plan de cuentas (RF-15..17)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/cuentas` | todos | Listar (filtros: tipo, activa, texto). |
| POST | `/cuentas` | tesorero+ | Crear cuenta. |
| GET | `/cuentas/{id}` | todos | Detalle. |
| PATCH | `/cuentas/{id}` | tesorero+ | Renombrar / activar / desactivar (sin movimientos). |
| GET | `/cuentas/{id}/extracto` | todos* | Extracto de cuenta (RF-32) con rango de fechas. |

`todos*`: el rol `vecino` solo accede a extractos de sus cuentas 430.xx/720.xx.

## 7. Asientos (RF-20..24)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/asientos` | todos | Libro diario paginado (filtros: fechas, cuenta, texto, estado, prefijo). |
| POST | `/asientos` | tesorero+ | Crear borrador (cabecera + apuntes). |
| GET | `/asientos/{id}` | todos | Detalle con apuntes. |
| PUT | `/asientos/{id}` | tesorero+ | Editar **solo borradores**. |
| DELETE | `/asientos/{id}` | tesorero+ | Eliminar **solo borradores**. |
| POST | `/asientos/{id}/confirmar` | tesorero+ | Valida cuadre (INV-01), asigna número, inmutable. |
| POST | `/asientos/{id}/rectificar` | tesorero+ | Genera contra-asiento enlazado (RF-22). |
| GET | `/asientos/export?formato=csv|xlsx` | tesorero+ | Exportación del diario (RF-24). |

### Esquema de creación (extracto)

```json
POST /api/v1/asientos
{
  "fecha": "2025-01-01",
  "descripcion": "Recibo comunidad piso 3 - Enero",
  "apuntes": [
    {"cuenta": "430.03", "debe": "50.00", "observaciones": null},
    {"cuenta": "720.03", "haber": "50.00", "observaciones": null}
  ]
}
→ 201 {"id": "...", "estado": "borrador", ...}
```

## 8. Libro mayor e informes (RF-30..32, RF-70..72)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/mayor?ejercicio=2025&con_cierre=true|false` | todos | Libro mayor (RF-31). |
| GET | `/mayor/trimestres?ejercicio=2025` | todos | Mayor por trimestres (RF-32). |
| GET | `/informes/resumen?ejercicio=2025` | todos | Resumen anual (RF-70). |
| GET | `/informes/resumen/export?formato=csv|xlsx|pdf` | tesorero+ | Exportación (RF-71). |
| GET | `/dashboard` | todos | Datos del panel (RF-72), adaptado al rol. |

## 9. Propiedades, recibos y cobros (RF-40..43)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/propiedades` | todos | Listar pisos con saldos (RF-43). |
| POST | `/propiedades` | admin | Crear propiedad. |
| PATCH | `/propiedades/{id}` | admin | Editar cuota/propietario/estado. |
| POST | `/recibos/emitir` | tesorero+ | Body: `{"ejercicio": 2025, "mes": 1, "propiedades": ["*"|ids]}`. Idempotente (INV-04). |
| GET | `/recibos` | todos* | Listar recibos (filtros: propiedad, estado, mes). |
| POST | `/cobros` | tesorero+ | Registrar cobro de 1..n recibos (RF-42). |
| GET | `/propiedades/{id}/estado-cuenta` | todos* | Estado de cuenta del piso. |

## 10. Derramas (RF-50..53)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| GET | `/derramas` | todos | Listar. |
| POST | `/derramas` | tesorero+ | Crear con partícipes y calendario (valida INV-05). |
| GET | `/derramas/{id}` | todos | Detalle: pagado/pendiente por partícipe. |
| POST | `/derramas/{id}/pagos` | tesorero+ | Registrar pago (genera asiento, RF-52). |
| POST | `/derramas/{id}/cerrar` | tesorero+ | Cerrar derrama (exige pendiente = 0 o confirmación). |
| GET | `/derramas/{id}/export?formato=csv|xlsx` | tesorero+ | Informe (RF-53). |

## 11. Administración (RF-80..83)

| Método | Ruta | Rol | Descripción |
|---|---|---|---|
| POST | `/admin/backups` | admin | Crear copia de seguridad (asíncrono; devuelve `202` + id de tarea). |
| GET | `/admin/backups` | admin | Historial (RF-82). |
| GET | `/admin/backups/{id}/download` | admin | Descargar fichero cifrado. |
| POST | `/admin/backups/restore` | admin | Subir fichero + `{"confirmacion": "RESTAURAR"}`; verifica SHA-256 y crea backup `pre-restore` automático (SPEC-010). |
| GET | `/admin/backups/tasks/{task_id}` | admin | Estado de tarea backup/restore. |
| GET | `/admin/auditoria` | admin | Log de auditoría con filtros (RF-83). |
| GET | `/health` | público | Liveness (sin datos sensibles). |
| GET | `/health/ready` | interno | Readiness (BD, migraciones). |

## 12. Compatibilidad y deprecación

- Campos nuevos: siempre opcionales (no rompen clientes).
- Eliminación/renombrado de campos o rutas ⇒ nueva versión mayor con periodo de
  convivencia mínimo de una release, anunciado en `CHANGELOG.md`.
