# SPEC-001 — Especificación funcional

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-002, SPEC-003, SPEC-005, SPEC-008 |

## 1. Propósito y alcance

Aplicación web para llevar la contabilidad por partida doble simplificada de una
comunidad de vecinos pequeña y autogestionada, publicada en Internet.

**Alcance derivado del libro real analizado** (`Libro_de_Contabilidad_2025.xlsm`):
plan de cuentas reducido, libro diario, libro mayor, cuotas mensuales fijas por
piso, derramas puntuales, resumen anual/trimestral y cierre de ejercicio.

**Fuera de alcance** (descartado explícitamente): remesas SEPA, coeficientes de
participación, gestión de juntas con quórum, multi-comunidad, modelo 347,
retenciones IRPF, conciliación bancaria N43, portal de propietarios con
notificaciones, multi-moneda.

## 2. Actores y roles

| Rol | Descripción |
|---|---|
| `admin` | Administrador de la comunidad. Acceso total: contabilidad, usuarios, backup/restore, cierre de ejercicio. |
| `tesorero` | Gestiona asientos, cuotas, derramas y consulta informes. Sin acceso a administración del sistema. |
| `vecino` | Solo lectura: consulta su estado de cuenta, resúmenes e informes públicos de la comunidad. |

## 3. Requisitos funcionales

### 3.1 Autenticación y usuarios

- **RF-01** El sistema permite iniciar sesión con email y contraseña (detalle en SPEC-005).
- **RF-02** El `admin` puede crear, desactivar y reactivar usuarios y asignarles rol.
- **RF-03** Un usuario puede cambiar su propia contraseña; el `admin` puede forzar el reseteo de la de cualquier usuario.
- **RF-04** El sistema registra en un log de auditoría cada inicio de sesión (éxito/fallo) y cada acción de escritura (quién, qué, cuándo).

### 3.2 Ejercicios contables

- **RF-10** El sistema gestiona ejercicios anuales (año natural). Solo puede haber un ejercicio `abierto` a la vez.
- **RF-11** Al crear un ejercicio se genera automáticamente el **asiento de apertura** a partir de los saldos de cierre del ejercicio anterior (si existe).
- **RF-12** El `admin` puede ejecutar el **cierre de ejercicio**: asiento de regularización de Pérdidas y Ganancias (cuenta 129) y asiento de cierre. Tras el cierre el ejercicio pasa a estado `cerrado` y es de solo lectura.
- **RF-13** El cierre es reversible únicamente mientras no exista un ejercicio posterior con asientos confirmados (reapertura controlada, solo `admin`, auditada).

### 3.3 Plan de cuentas

- **RF-15** El sistema incluye un plan de cuentas precargado: `570` Caja, `572` Banco, `410` Proveedores, `430.xx` Deuda cuota comunidad (por piso), `720.xx` Vecinos - Cuota (por piso), `626` Servicios bancarios, `628` Suministros, `629` Otros servicios, `129` Pérdidas y Ganancias.
- **RF-16** `admin` y `tesorero` pueden crear cuentas nuevas y desactivar cuentas sin movimientos. No se puede eliminar una cuenta con movimientos.
- **RF-17** Cada cuenta tiene: código (único), nombre, tipo (`activo`, `pasivo`, `ingreso`, `gasto`, `resultado`) y estado (`activa`/`inactiva`).

### 3.4 Libro diario (asientos)

- **RF-20** Un asiento contiene: fecha, número (secuencial por ejercicio, con prefijos `A/` apertura, `R/` regularización, `C/` cierre), descripción y ≥2 apuntes (cuenta, debe o haber, observaciones). **Regla de cuadre**: Σdebe = Σhaber; el sistema rechaza asientos descuadrados.
- **RF-21** Los asientos se crean en estado `borrador` y se **confirman** explícitamente. Solo los confirmados afectan a mayor e informes.
- **RF-22** Los asientos confirmados son **inmutables**. Para corregir uno se genera un **asiento de rectificación** (contra-asiento) enlazado al original.
- **RF-23** Los importes se almacenan y calculan como decimales exactos con 2 decimales (nunca coma flotante).
- **RF-24** El libro diario se puede filtrar por rango de fechas, cuenta, texto y tipo, y exportar a CSV y XLSX.

### 3.5 Libro mayor

- **RF-30** El libro mayor se calcula a partir de los asientos confirmados: por cuenta, suma de debe, suma de haber y saldo.
- **RF-31** Debe ofrecer dos vistas: **con** asiento de cierre y **sin** asiento de cierre (como en el libro Excel de referencia).
- **RF-32** Debe ofrecer desglose por trimestres y detalle de movimientos de una cuenta (extracto de cuenta).

### 3.6 Propiedades (pisos) y cuotas

- **RF-40** El sistema gestiona propiedades (pisos) con: identificador (ej. "Piso 1"), propietario asociado (usuario opcional), cuota mensual fija en euros y cuentas contables vinculadas (`430.xx` y `720.xx`).
- **RF-41** **Emisión de recibos**: acción que genera, para un mes dado, el asiento de recibo de cada piso (cargo a `430.xx`, abono a `720.xx` por el importe de la cuota). Idempotente: no puede emitirse dos veces el mismo mes/piso.
- **RF-42** **Registro de cobro**: acción que registra el pago de uno o varios recibos de un piso (cargo a `572` Banco, abono a `430.xx`), admitiendo pagos que agrupan varios meses (ej. "Cuota enero-febrero").
- **RF-43** El sistema muestra por piso: recibos emitidos, cobrados, pendientes y saldo (deudor o a favor).

### 3.7 Derramas

- **RF-50** Una derrama tiene: nombre, descripción, importe total, lista de partícipes con su parte (importes fijos, no coeficientes) y un calendario de pagos fraccionados (ej. Pago 1, Pago 2, Extra).
- **RF-51** El sistema valida que la suma de las partes = importe total de la derrama.
- **RF-52** Cada pago registrado de derrama genera su asiento contable y actualiza el pendiente por partícipe.
- **RF-53** Informe de derrama: pagado/pendiente por partícipe y total, exportable a CSV/XLSX.

### 3.8 Proveedores y gastos

- **RF-60** El sistema registra gastos con proveedor opcional (texto libre o entidad `proveedor`), mediante asientos que usan las cuentas de gasto (626/628/629) o `410` Proveedores para gasto devengado con pago posterior.
- **RF-61** Alta rápida de gasto: formulario que genera el asiento (gasto contra banco, o gasto contra proveedores + pago posterior).

### 3.9 Resumen e informes

- **RF-70** **Resumen anual**: saldo inicial, ingresos por trimestre y total (por piso), gastos por trimestre y total (por cuenta), pendiente de cobro/pago, saldo final del periodo y saldo final acumulado — replicando la hoja "Resumen" del libro de referencia.
- **RF-71** Todos los informes son exportables a **CSV** y **XLSX**; el resumen anual además a **PDF**.
- **RF-72** Panel de inicio (dashboard) con: saldo de banco, pendientes de cobro por piso, últimos asientos y estado del ejercicio.

### 3.10 Administración del sistema

- **RF-80** El `admin` puede **crear una copia de seguridad** completa (base de datos + metadatos de versión) desde la interfaz, descargable como fichero cifrado (detalle en SPEC-010).
- **RF-81** El `admin` puede **restaurar** una copia de seguridad subiendo el fichero, con doble confirmación y verificación de integridad previa (SPEC-010).
- **RF-82** El sistema lista el historial de copias creadas/restauradas (fecha, usuario, tamaño, resultado).
- **RF-83** El `admin` puede consultar el log de auditoría (RF-04) con filtros por usuario, acción y fechas.

## 4. Reglas de negocio transversales

- **RN-01** Ningún dato contable confirmado se borra físicamente jamás (soft-delete / contra-asiento).
- **RN-02** Toda acción de negocio disponible en la UI existe también como endpoint de API documentado (SPEC-003).
- **RN-03** Las fechas de los asientos deben pertenecer al ejercicio abierto (salvo asientos de apertura/cierre generados por el sistema).
- **RN-04** Idioma de la interfaz y de los informes: español (formato de número `1.234,56 €`, fechas `dd/mm/aaaa`).
