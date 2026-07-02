# SPEC-002 — Modelo de dominio y de datos

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-001, SPEC-003, SPEC-007 |

## 1. Lenguaje ubicuo

| Término | Definición |
|---|---|
| **Ejercicio** | Periodo contable anual (año natural). Estados: `abierto`, `cerrado`. |
| **Cuenta** | Elemento del plan de cuentas (código PGC simplificado, ej. `430.01`). |
| **Asiento** | Anotación del libro diario compuesta por ≥2 apuntes cuadrados. |
| **Apunte** | Línea de un asiento: cuenta + importe al debe o al haber. |
| **Propiedad** | Piso/local de la comunidad con cuota mensual fija. |
| **Recibo** | Devengo mensual de la cuota de una propiedad. |
| **Cobro** | Pago recibido que liquida uno o varios recibos. |
| **Derrama** | Gasto extraordinario repartido entre partícipes en pagos fraccionados. |
| **Copia de seguridad** | Export íntegro y cifrado de la base de datos. |

## 2. Diagrama entidad-relación (lógico)

```
usuario 1───n log_auditoria
usuario 1───n propiedad (propietario, opcional)

ejercicio 1───n asiento 1───n apunte n───1 cuenta
asiento 0..1───1 asiento (rectifica_a)

propiedad 1───n recibo n───1 asiento (asiento_emision)
recibo n───1 cobro (opcional)          cobro n───1 asiento

derrama 1───n derrama_participe 1───n derrama_pago n───1 asiento

backup n───1 usuario (creado_por)
```

## 3. Esquema PostgreSQL (DDL de referencia)

> Notación: tipos PostgreSQL 16. Todos los `id` son `uuid DEFAULT gen_random_uuid()`.
> Todas las tablas llevan `created_at timestamptz NOT NULL DEFAULT now()` y
> `updated_at timestamptz` (trigger). Importes: `numeric(12,2)` — **nunca float**.

### 3.1 `usuario`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| email | citext | UNIQUE, NOT NULL |
| nombre | text | NOT NULL |
| password_hash | text | NOT NULL (Argon2id, SPEC-005) |
| rol | text | CHECK (rol IN ('admin','tesorero','vecino')) |
| activo | boolean | NOT NULL DEFAULT true |
| totp_secret | text | NULL (2FA opcional, cifrado en reposo) |
| ultimo_login | timestamptz | NULL |
| intentos_fallidos | smallint | NOT NULL DEFAULT 0 |
| bloqueado_hasta | timestamptz | NULL |

### 3.2 `ejercicio`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| anio | smallint | UNIQUE, NOT NULL |
| estado | text | CHECK (estado IN ('abierto','cerrado')) |
| fecha_apertura | date | NOT NULL |
| fecha_cierre | date | NULL |

Restricción parcial: `CREATE UNIQUE INDEX ux_ejercicio_abierto ON ejercicio((estado)) WHERE estado='abierto';`

### 3.3 `cuenta`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| codigo | text | UNIQUE, NOT NULL (ej. '430.01') |
| nombre | text | NOT NULL |
| tipo | text | CHECK (tipo IN ('activo','pasivo','ingreso','gasto','resultado')) |
| activa | boolean | NOT NULL DEFAULT true |

### 3.4 `asiento`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| ejercicio_id | uuid | FK → ejercicio, NOT NULL |
| numero | integer | NOT NULL |
| prefijo | text | CHECK (prefijo IN ('','A','R','C')) DEFAULT '' |
| fecha | date | NOT NULL |
| descripcion | text | NOT NULL |
| estado | text | CHECK (estado IN ('borrador','confirmado','anulado')) |
| rectifica_a | uuid | FK → asiento, NULL |
| confirmado_por | uuid | FK → usuario, NULL |
| confirmado_en | timestamptz | NULL |

`UNIQUE (ejercicio_id, prefijo, numero)`. La numeración se asigna al confirmar,
mediante secuencia por ejercicio con bloqueo (evitar huecos/duplicados).

### 3.5 `apunte`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| asiento_id | uuid | FK → asiento ON DELETE CASCADE (solo borradores) |
| cuenta_id | uuid | FK → cuenta, NOT NULL |
| debe | numeric(12,2) | NOT NULL DEFAULT 0, CHECK (debe >= 0) |
| haber | numeric(12,2) | NOT NULL DEFAULT 0, CHECK (haber >= 0) |
| observaciones | text | NULL |

`CHECK ((debe = 0) <> (haber = 0))` — cada apunte va al debe **o** al haber.
El cuadre Σdebe = Σhaber se valida en servicio + trigger diferido al confirmar.

### 3.6 `propiedad`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| nombre | text | UNIQUE, NOT NULL (ej. 'Piso 3') |
| propietario_id | uuid | FK → usuario, NULL |
| cuota_mensual | numeric(12,2) | NOT NULL, CHECK (>= 0) |
| cuenta_deuda_id | uuid | FK → cuenta (430.xx), NOT NULL |
| cuenta_ingreso_id | uuid | FK → cuenta (720.xx), NOT NULL |
| activa | boolean | NOT NULL DEFAULT true |

### 3.7 `recibo`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| propiedad_id | uuid | FK → propiedad, NOT NULL |
| ejercicio_id | uuid | FK → ejercicio, NOT NULL |
| mes | smallint | CHECK (mes BETWEEN 1 AND 12) |
| importe | numeric(12,2) | NOT NULL |
| estado | text | CHECK (estado IN ('pendiente','cobrado','anulado')) |
| asiento_emision_id | uuid | FK → asiento, NOT NULL |
| cobro_id | uuid | FK → cobro, NULL |

`UNIQUE (propiedad_id, ejercicio_id, mes)` — garantiza idempotencia de RF-41.

### 3.8 `cobro`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| propiedad_id | uuid | FK → propiedad, NOT NULL |
| fecha | date | NOT NULL |
| importe | numeric(12,2) | NOT NULL, CHECK (> 0) |
| asiento_id | uuid | FK → asiento, NOT NULL |
| observaciones | text | NULL |

### 3.9 `derrama`, `derrama_participe`, `derrama_pago`

```
derrama(id, nombre UNIQUE, descripcion, importe_total numeric(12,2),
        estado CHECK IN ('abierta','cerrada'))

derrama_participe(id, derrama_id FK, nombre text,
        propiedad_id FK NULL, parte_total numeric(12,2))
  -- CHECK a nivel de servicio: Σ parte_total = derrama.importe_total (RF-51)

derrama_pago(id, participe_id FK, concepto text,  -- 'Pago 1', 'Extra'…
        fecha date, importe numeric(12,2) CHECK (> 0),
        asiento_id FK → asiento NOT NULL)
```

### 3.10 `log_auditoria`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | bigint | PK (identity) |
| usuario_id | uuid | FK → usuario, NULL (fallos de login) |
| accion | text | NOT NULL (ej. 'asiento.confirmar') |
| entidad | text | NULL |
| entidad_id | uuid | NULL |
| detalle | jsonb | NULL |
| ip | inet | NULL |
| ts | timestamptz | NOT NULL DEFAULT now() |

Tabla **append-only**: sin UPDATE/DELETE (revocados a nivel de rol de BD).

### 3.11 `backup`

| Columna | Tipo | Restricciones |
|---|---|---|
| id | uuid | PK |
| tipo | text | CHECK (tipo IN ('manual','programado','pre-restore')) |
| fichero | text | NOT NULL (nombre lógico) |
| tamano_bytes | bigint | NOT NULL |
| sha256 | text | NOT NULL |
| creado_por | uuid | FK → usuario, NULL |
| resultado | text | CHECK (resultado IN ('ok','error')) |

## 4. Invariantes de dominio

- **INV-01** Todo asiento confirmado cuadra: Σdebe = Σhaber (2 decimales exactos).
- **INV-02** Un ejercicio `cerrado` no admite ninguna escritura contable.
- **INV-03** El saldo del libro mayor de cualquier cuenta = Σdebe − Σhaber de sus apuntes confirmados; los informes nunca almacenan agregados persistentes (se calculan o cachean con invalidación).
- **INV-04** `recibo` único por (propiedad, ejercicio, mes).
- **INV-05** Σ partes de derrama = importe total; Σ pagos de un partícipe ≤ su parte.
- **INV-06** Un usuario `vecino` solo lee datos; jamás posee asientos confirmados.

## 5. Migraciones

- Herramienta: **Alembic**, una migración por cambio de esquema, siempre con `downgrade` funcional.
- Datos semilla (plan de cuentas RF-15, usuario admin inicial) en migración de datos separada e idempotente.
