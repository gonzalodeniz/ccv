# SPEC-004 — Especificación visual y de interfaz (estilo Jira / Atlassian)

| Campo | Valor |
|---|---|
| Estado | Aprobada |
| Versión | 1.0 |
| Fecha | 2026-07-02 |
| Dependencias | SPEC-001, SPEC-003 |

> **Nota de interpretación**: "el frontend debe utilizar el skill Jira" se
> interpreta como que la interfaz sigue el **lenguaje visual de Jira/Atlassian
> Design System**: barra lateral de navegación, tokens de color y tipografía
> Atlassian, tablas densas, badges de estado tipo "lozenge", modales y patrones
> de interacción propios de Jira. Si se refería a otra cosa (p. ej. integración
> con Jira Cloud), debe corregirse esta SPEC antes de implementar.

## 1. Principios de diseño

- **UI-01** Estética Jira: limpia, densa en datos, jerarquía tipográfica clara,
  sin decoración superflua. La contabilidad es una herramienta de trabajo.
- **UI-02** Español en toda la interfaz; números `1.234,56 €`; fechas `dd/mm/aaaa` (RN-04).
- **UI-03** Responsive: uso principal en escritorio; consulta (dashboard, estado
  de cuenta) plenamente usable en móvil ≥360 px.
- **UI-04** Accesibilidad WCAG 2.1 AA: contraste ≥4.5:1, navegación por teclado
  completa, `aria-labels`, foco visible.

## 2. Tokens de diseño (Atlassian Design Tokens)

| Token | Valor | Uso |
|---|---|---|
| `color.brand` | `#0052CC` (B400) | Acciones primarias, enlaces |
| `color.brand.hover` | `#0747A6` (B500) | Hover de primarios |
| `color.text` | `#172B4D` (N800) | Texto principal |
| `color.text.subtle` | `#6B778C` (N200) | Texto secundario |
| `color.background` | `#FFFFFF` / `#F4F5F7` (N20) | Superficie / fondo app |
| `color.border` | `#DFE1E6` (N40) | Bordes, separadores |
| `color.success` | `#36B37E` (G300) | Cobrado, cuadrado, OK |
| `color.warning` | `#FFAB00` (Y300) | Pendiente, borrador |
| `color.danger` | `#DE350B` (R400) | Descuadre, error, deudor |
| Tipografía | `-apple-system, "Segoe UI", Roboto, Arial, sans-serif` | Sistema (como Jira) |
| Tamaños | 24/20/16 px títulos; 14 px cuerpo; 12 px auxiliar | |
| Radio | 3 px | Botones, inputs, tarjetas |
| Espaciado | Escala de 8 px (4/8/16/24/32) | |
| Importes | Fuente tabular (`font-variant-numeric: tabular-nums`), alineados a la derecha | Tablas contables |

Modo oscuro: fase 2 (no bloqueante), usando los tokens dark de Atlassian.

## 3. Estructura de navegación (layout Jira)

```
┌──────┬────────────────────────────────────────────┐
│ Side │  Topbar: buscador global · ejercicio activo │
│ bar  │          · avatar/menú usuario              │
│      ├────────────────────────────────────────────┤
│ 🏠 Inicio        │                                 │
│ 📒 Diario        │        Área de contenido        │
│ 📚 Mayor         │   (breadcrumb + título + tabs)  │
│ 🏢 Pisos y cuotas│                                 │
│ 🧾 Derramas      │                                 │
│ 📊 Informes      │                                 │
│ ⚙️ Administración│  (solo admin)                   │
└──────┴────────────────────────────────────────────┘
```

- Sidebar colapsable (patrón Jira), estado persistido por usuario.
- El selector de **ejercicio** vive en la topbar y afecta a toda la app; los
  ejercicios cerrados muestran un banner "Solo lectura".

## 4. Pantallas

### 4.1 Login (`/login`)

- Tarjeta centrada estilo Atlassian: logo, email, contraseña, botón primario.
- Campo TOTP solo si el usuario tiene 2FA activo (segundo paso).
- Mensajes de error genéricos ("Credenciales no válidas") — nunca revelar si el
  email existe (SEC-05). Aviso de bloqueo temporal tras N intentos.

### 4.2 Inicio / Dashboard (RF-72)

- 4 tarjetas KPI: Saldo banco · Pendiente de cobro · Ingresos del año · Gastos del año.
- Tabla "Pendientes por piso" con lozenges: `AL DÍA` (verde), `PENDIENTE` (amarillo), `DEUDOR` (rojo).
- Lista "Últimos asientos" (10) con enlace al diario.
- Vista del rol `vecino`: solo su piso y los totales de la comunidad.

### 4.3 Libro diario

- Tabla densa tipo Jira: Fecha · Nº · Descripción · Cuenta · Debe · Haber · Estado · Obs.
- Filtros en barra superior (patrón filtros de Jira): rango de fechas, cuenta,
  texto, estado; chips de filtros activos eliminables.
- Estados como lozenge: `BORRADOR` (gris), `CONFIRMADO` (verde), `ANULADO` (rojo tachado).
- Fila de asiento expandible para ver apuntes agrupados.
- **Editor de asiento** en modal ancho (patrón "crear incidencia" de Jira):
  cabecera (fecha, descripción) + grid editable de apuntes con autocompletado de
  cuenta y **pie de cuadre en vivo**: `Debe: 100,00 € · Haber: 95,00 € · Descuadre: 5,00 €`
  en rojo; el botón "Confirmar" se deshabilita si no cuadra.
- Acciones por fila (menú `⋯`): Ver, Editar (borrador), Confirmar, Rectificar, Exportar.

### 4.4 Libro mayor

- Tabs (patrón Jira): "Con cierre" / "Sin cierre" / "Por trimestres".
- Tabla: Cuenta · Código · Debe · Haber · Saldo (saldo negativo en rojo).
- Clic en cuenta → panel lateral deslizante (patrón Jira issue panel) con el
  extracto de la cuenta y botón "Ver en diario".

### 4.5 Pisos y cuotas

- Tarjetas o tabla de propiedades: nombre, propietario, cuota, saldo, lozenge de estado.
- Botón primario "Emitir recibos del mes" → modal con mes, ejercicio y
  vista previa de asientos a generar; confirma con resumen.
- "Registrar cobro": modal con selección de recibos pendientes (checkboxes),
  total calculado y fecha.
- Detalle de piso: timeline de recibos/cobros (patrón actividad de Jira).

### 4.6 Derramas

- Lista con progreso (barra): pagado/total y lozenge `ABIERTA`/`CERRADA`.
- Detalle: tabla partícipes × pagos (matriz como en el Excel de referencia),
  celdas pagadas en verde, pendientes en amarillo; totales por fila y columna.
- "Registrar pago" en modal.

### 4.7 Informes

- Resumen anual replicando la hoja "Resumen": secciones Saldo inicial, Ingresos,
  Gastos, Pendiente cobro/pago, Saldo final; columnas por trimestre + total.
- Botones de exportación: CSV · XLSX · PDF.

### 4.8 Administración (solo admin)

- Tabs: **Usuarios** · **Copias de seguridad** · **Auditoría** · **Ejercicios**.
- Copias de seguridad: botón "Crear copia ahora" (con spinner y toast al acabar),
  tabla histórica (fecha, usuario, tamaño, SHA-256 abreviado, estado, descargar).
- **Restaurar**: zona de subida de fichero + campo de confirmación donde el admin
  debe teclear `RESTAURAR` (patrón de confirmación destructiva de Jira/GitHub) +
  aviso en banner rojo de que se creará una copia previa automática.
- Auditoría: tabla filtrable (usuario, acción, entidad, fechas).

## 5. Componentes y patrones transversales

- **Toasts** (flag de Atlassian) para confirmaciones; **banners** para estados
  persistentes (ejercicio cerrado, modo mantenimiento).
- **Modales de confirmación** para toda acción irreversible (confirmar asiento,
  cerrar ejercicio, restaurar backup) con resumen de consecuencias.
- **Estados vacíos** ilustrados con acción sugerida ("Aún no hay asientos — Crear el primero").
- **Esqueletos de carga** (skeleton) en tablas, nunca spinners a pantalla completa.
- Errores de API (Problem Details) → mensaje humano + `trace_id` copiable.

## 6. Rendimiento percibido

- Primer render de cada pantalla < 1 s en LAN doméstica (PERF-04).
- Tablas > 500 filas: paginación de servidor (nunca cargar el diario completo).
