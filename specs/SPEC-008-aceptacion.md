# SPEC-008 — Criterios de aceptación

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-001, SPEC-003, SPEC-005, SPEC-010 |

Formato Gherkin. Cada escenario se automatiza (API o e2e, según SPEC-009) y
referencia el requisito que verifica. Lista no exhaustiva: cubre los flujos
críticos; los casos de borde adicionales se derivan en los tests.

## CA-01 — Inicio de sesión seguro (RF-01, SEC-04..06)

```gherkin
Escenario: Login correcto
  Dado un usuario activo "tesorera@comunidad.es" con contraseña válida
  Cuando envía sus credenciales a POST /api/v1/auth/login
  Entonces recibe 200 con cookie de sesión HttpOnly y Secure
  Y el login queda registrado en el log de auditoría

Escenario: Credenciales incorrectas sin enumeración
  Cuando envía un email inexistente o una contraseña errónea
  Entonces recibe 401 con el mismo mensaje genérico en ambos casos

Escenario: Bloqueo por fuerza bruta
  Dado 5 intentos fallidos consecutivos para el mismo usuario
  Cuando intenta iniciar sesión de nuevo
  Entonces recibe 423 y no puede autenticarse durante 15 minutos

Escenario: Admin requiere 2FA
  Dado un usuario con rol "admin" sin TOTP configurado
  Cuando inicia sesión
  Entonces el sistema le exige configurar 2FA antes de acceder a otra función
```

## CA-02 — Autorización por rol (SEC-08, SEC-09)

```gherkin
Escenario: Vecino no puede crear asientos
  Dado un usuario con rol "vecino" autenticado
  Cuando llama a POST /api/v1/asientos
  Entonces recibe 403

Escenario: Vecino no accede al estado de cuenta de otro piso (IDOR)
  Dado un vecino propietario del Piso 1
  Cuando solicita GET /api/v1/propiedades/{piso2}/estado-cuenta
  Entonces recibe 403
```

## CA-03 — Cuadre de asientos (RF-20, INV-01)

```gherkin
Escenario: Asiento descuadrado rechazado al confirmar
  Dado un borrador con Debe 100,00 y Haber 95,00
  Cuando el tesorero llama a POST /asientos/{id}/confirmar
  Entonces recibe 422 con type ".../asiento-descuadrado"
  Y el asiento sigue en estado "borrador" sin número asignado

Escenario: Confirmación válida asigna número secuencial
  Dado un borrador cuadrado y que el último asiento confirmado es el nº 7
  Cuando se confirma
  Entonces el asiento queda "confirmado" con número 8 e inmutable
```

## CA-04 — Inmutabilidad y rectificación (RF-22, RN-01)

```gherkin
Escenario: No se puede editar un asiento confirmado
  Dado un asiento confirmado
  Cuando se llama a PUT /asientos/{id} o DELETE /asientos/{id}
  Entonces recibe 422

Escenario: Rectificación genera contra-asiento enlazado
  Cuando el tesorero llama a POST /asientos/{id}/rectificar
  Entonces se crea un borrador con los apuntes invertidos y rectifica_a = {id}
```

## CA-05 — Emisión de recibos idempotente (RF-41, INV-04)

```gherkin
Escenario: Emitir recibos de enero para 3 pisos
  Dado el ejercicio 2025 abierto y 3 propiedades activas (cuotas 25/25/50)
  Cuando se llama a POST /recibos/emitir con mes=1 y propiedades="*"
  Entonces se crean 3 recibos y 3 asientos confirmados (430.xx a 720.xx)

Escenario: Segunda emisión del mismo mes no duplica
  Dado recibos de enero ya emitidos
  Cuando se repite la misma llamada (misma Idempotency-Key o no)
  Entonces recibe 409 y no se crea ningún recibo ni asiento adicional
```

## CA-06 — Cobro que agrupa meses (RF-42, RF-43)

```gherkin
Escenario: Cobro de dos recibos en un solo pago
  Dado el Piso 1 con recibos de enero y febrero pendientes (25 € cada uno)
  Cuando se registra un cobro de 50,00 € seleccionando ambos recibos
  Entonces ambos recibos pasan a "cobrado"
  Y se crea un asiento confirmado: 50,00 al debe de 572 y al haber de 430.01
  Y el estado de cuenta del Piso 1 muestra saldo 0
```

## CA-07 — Derrama (RF-50..52, INV-05)

```gherkin
Escenario: Derrama con partes que no suman el total
  Cuando se crea una derrama de 21.377,02 € cuyas partes suman 21.000,00 €
  Entonces recibe 422

Escenario: Pago de derrama genera asiento y actualiza pendiente
  Dada una derrama con partícipe "Sari" (parte 5.661,47 €)
  Cuando se registra el "Pago 1" de 2.606,23 €
  Entonces el pendiente de Sari es 3.055,24 €
  Y existe un asiento confirmado por ese importe
```

## CA-08 — Cierre de ejercicio (RF-12, INV-02)

```gherkin
Escenario: Cierre genera regularización y bloquea el ejercicio
  Dado el ejercicio 2025 con ingresos 1.200,00 y gastos 506,35
  Cuando el admin ejecuta POST /ejercicios/{2025}/cerrar
  Entonces se crean los asientos R/ y C/ y el resultado llevado a 129 es 693,65
  Y cualquier intento posterior de crear o confirmar asientos en 2025 devuelve 422

Escenario: Apertura del ejercicio siguiente arrastra saldos
  Cuando el admin crea el ejercicio 2026
  Entonces el asiento A/1 refleja el saldo final de banco del cierre de 2025
```

## CA-09 — Resumen anual coherente (RF-70)

```gherkin
Escenario: El resumen replica el libro de referencia
  Dado el juego de datos del libro 2025 (fixture "acequia-alta-2025")
  Cuando se solicita GET /informes/resumen?ejercicio=2025
  Entonces saldo inicial = 672,93; ingresos = 1.200,00; gastos = 506,35;
    saldo final del periodo = 693,65 y saldo final acumulado = 1.366,58
```

## CA-10 — Copia de seguridad y restauración (RF-80..82, SPEC-010)

```gherkin
Escenario: Crear backup descargable
  Dado un admin autenticado con 2FA
  Cuando llama a POST /admin/backups
  Entonces recibe 202 y, al completarse la tarea, el backup aparece en el
    historial con tamaño y SHA-256, y puede descargarse cifrado

Escenario: Restauración con doble confirmación
  Dado un fichero de backup válido
  Cuando el admin lo sube sin el campo confirmacion="RESTAURAR"
  Entonces recibe 422 y no se restaura nada
  Cuando lo repite con la confirmación correcta
  Entonces el sistema crea primero un backup "pre-restore", verifica el SHA-256,
    restaura los datos y lo registra en auditoría

Escenario: Fichero corrupto rechazado
  Dado un fichero cuyo SHA-256 no coincide con su manifiesto
  Cuando el admin intenta restaurarlo
  Entonces recibe 422 y la base de datos no se modifica

Escenario: Ciclo completo backup → restore sin pérdida
  Dado un estado con N asientos confirmados
  Cuando se crea un backup, se añade un asiento nuevo y se restaura el backup
  Entonces el sistema vuelve a tener exactamente los N asientos originales
```

## CA-11 — Cabeceras y hardening (SEC-13, SEC-14)

```gherkin
Escenario: Cabeceras de seguridad presentes
  Cuando se solicita cualquier página en producción
  Entonces la respuesta incluye HSTS, CSP, X-Content-Type-Options y X-Frame-Options

Escenario: Swagger no disponible en producción
  Cuando se solicita /docs con ENVIRONMENT=prod
  Entonces recibe 404
```

## CA-12 — Interfaz (SPEC-004) — verificados por e2e

```gherkin
Escenario: El editor de asientos muestra el descuadre en vivo
  Dado el modal de nuevo asiento con Debe 100,00 y Haber 95,00
  Entonces se muestra "Descuadre: 5,00 €" en rojo y el botón Confirmar deshabilitado

Escenario: Ejercicio cerrado en solo lectura
  Dado el ejercicio 2024 cerrado seleccionado en la topbar
  Entonces se muestra el banner "Solo lectura" y no aparecen botones de creación
```
