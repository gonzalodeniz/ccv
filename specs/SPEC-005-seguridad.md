# SPEC-005 — Especificación de seguridad

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-003, SPEC-007, SPEC-010 |

Contexto: la aplicación estará **publicada en Internet** y maneja datos
personales (nombres, emails, deudas) de una comunidad de vecinos → aplica RGPD/LOPDGDD.
Referencia de amenazas: OWASP Top 10 (2021) y OWASP ASVS nivel 2.

## 1. Autenticación

- **SEC-01** Contraseñas con **Argon2id** (parámetros mínimos: m=64 MiB, t=3, p=4). Nunca MD5/SHA sin sal ni bcrypt con coste < 12 como alternativa.
- **SEC-02** Política de contraseñas: mínimo 12 caracteres, comprobación contra lista de contraseñas comprometidas (p. ej. diccionario local tipo HIBP offline). Sin caducidad forzada periódica; sí caducidad de contraseñas temporales (24 h, un solo uso).
- **SEC-03** **2FA TOTP (RFC 6238)** disponible para todos los roles y **obligatorio para `admin`**. Secretos TOTP cifrados en reposo (AES-256-GCM con clave de aplicación).
- **SEC-04** Bloqueo progresivo: 5 fallos → 15 min; 10 fallos → 1 h. Contador por usuario + rate limit por IP en `/auth/login` (10 req/min).
- **SEC-05** Respuestas de login sin enumeración de usuarios (mensaje genérico, mismo tiempo de respuesta aproximado).
- **SEC-06** Sesiones con **cookies HttpOnly, Secure, SameSite=Lax**, ID de sesión aleatorio ≥128 bits, expiración: 30 min inactividad / 12 h absoluta. Rotación de ID en login y en elevación de privilegios. Cierre de sesión invalida servidor-side.
- **SEC-07** Protección **CSRF** con token sincronizado (double-submit) en toda mutación; el frontend lo envía en cabecera `X-CSRF-Token`.

## 2. Autorización

- **SEC-08** RBAC con tres roles (`admin`, `tesorero`, `vecino`) aplicado **en el backend** en cada endpoint (dependencias FastAPI); la ocultación en UI es solo cosmética.
- **SEC-09** Comprobación de propiedad a nivel de objeto (IDOR): un `vecino` solo accede a recursos de su propiedad (extractos 430.xx/720.xx, sus recibos). Tests específicos obligatorios (SPEC-009).
- **SEC-10** Principio de mínimo privilegio en BD: el usuario de aplicación no puede `DROP`, ni `UPDATE/DELETE` sobre `log_auditoria`; el backup/restore usa credencial separada.

## 3. Protección de la aplicación

- **SEC-11** Toda entrada validada con **Pydantic v2** (tipos estrictos, longitudes máximas, decimales). Consultas solo vía ORM/parámetros ligados — SQL dinámico prohibido.
- **SEC-12** Salida escapada por defecto (framework de frontend); prohibido `innerHTML`/`dangerouslySetInnerHTML` con datos de usuario. CSP estricta: `default-src 'self'`, sin `unsafe-inline` en scripts.
- **SEC-13** Cabeceras obligatorias: `Strict-Transport-Security` (≥1 año, includeSubDomains), `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: DENY`, CSP (SEC-12).
- **SEC-14** En producción: **desactivado** Swagger UI/Redoc y modo debug; `openapi.json` solo para autenticados. Sin trazas de stack en respuestas.
- **SEC-15** Rate limiting global por IP (p. ej. 100 req/min) y estricto en endpoints sensibles (login, restore). Respuesta `429` con `Retry-After`.
- **SEC-16** Subida de ficheros (restore): tamaño máximo configurable (por defecto 512 MiB), validación de formato y SHA-256 antes de procesar, almacenada fuera del docroot, nunca ejecutable.
- **SEC-17** TLS obligatorio extremo a extremo: reverse proxy (Traefik/Caddy) con certificados Let's Encrypt, TLS ≥1.2, redirección 80→443. La app rechaza tráfico no HTTPS (confía solo en `X-Forwarded-Proto` del proxy declarado).

## 4. Secretos y configuración

- **SEC-18** Secretos (BD, clave de sesión, clave de cifrado de backups/TOTP, pepper) solo por variables de entorno / Docker secrets. Nunca en el repositorio; `.env.example` sin valores reales. Rotación documentada en SPEC-010.
- **SEC-19** Imágenes Docker sin usuario root (usuario `app`, UID fijo), sistema de ficheros de solo lectura donde sea posible, `no-new-privileges:true`.

## 5. Datos personales (RGPD)

- **SEC-20** Registro de actividades de tratamiento mínimo documentado; base jurídica: gestión de la comunidad (interés legítimo/obligación LPH).
- **SEC-21** Derechos ARSOPL: el `admin` puede exportar los datos de un usuario y anonimizar usuarios dados de baja (se conserva la contabilidad, se anonimiza el dato personal no exigido legalmente).
- **SEC-22** Retención: contabilidad ≥6 años (Código de Comercio); logs de auditoría 2 años; backups según SPEC-010.
- **SEC-23** Cifrado en reposo de backups (SPEC-010) y de secretos TOTP (SEC-03). La BD reside en volumen del servidor con disco cifrado recomendado (documentado, no forzado por la app).

## 6. Auditoría y monitorización de seguridad

- **SEC-24** Log de auditoría append-only (SPEC-002 §3.10) para: login ok/ko, cambios de contraseña, altas/cambios de usuario, confirmación/rectificación de asientos, cierre/reapertura de ejercicio, backup y restore.
- **SEC-25** Alertas (log estructurado + regla): ≥10 logins fallidos/5 min, restore ejecutado, reapertura de ejercicio.

## 7. Ciclo de vida seguro

- **SEC-26** Escaneo de dependencias en CI (`pip-audit`, `npm audit`) y de imagen (`trivy`); build falla con vulnerabilidad crítica sin mitigar.
- **SEC-27** Tests de seguridad automatizados obligatorios (SPEC-009): autorización por rol en cada endpoint, IDOR, CSRF, cabeceras, bloqueo de cuenta.
- **SEC-28** Gestión de vulnerabilidades: parches críticos < 7 días.
