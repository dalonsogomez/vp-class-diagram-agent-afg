# 04 · SERVIGRUA — Empresa de servicios de grúas

> Enunciado adicional ("Más enunciados para practicar PUD con UML"). Es el más grande del conjunto: cubre avisos, diario de servicios, albaranes, facturación, gastos de mantenimiento y combustible, dietas e informes.

## 1. Resumen ejecutivo

Empresa que presta servicios de grúas (vehículos pesados) a clientes. Tiene grúas (con tarifas según tonelaje) y conductores. El ciclo es: presupuesto → si se acepta → `Aviso de servicio` → `Diario de Servicios` (asignación diaria conductor↔grúa) → `Albarán de Trabajo` (firmado al finalizar) → `Factura` (mensual por cliente). Además gestiona gastos de mantenimiento (acreedores), combustible (conductor) y dietas (conductor). Informe de ganancias por vehículo entre fechas.

## 2. Apartados pedidos

El enunciado no detalla puntos por apartado (es práctica), pero pide implícitamente lo habitual:

| Apartado | Entregable |
|---|---|
| BD del sistema completo | **BD** ← se modela aquí |
| Vista lógica de algún proceso | **VL del proceso "Seguimiento de una solicitud de servicio"** ← se modela aquí (es el proceso destacado explícitamente con ese nombre en el enunciado) |

## 3. Análisis Abbott

### 3.1 Sustantivos persistentes

| Sustantivo | Decisión | Razón |
|---|---|---|
| Empresa | sistema | no clase |
| Grúa | `Grua` | matrícula PK, marca, modelo, tonelaje |
| Conductor | `Conductor` | NIF, nombre, datos para pagar sueldo |
| Tarifa (precio salida, km, hora) | `TarifaTonelaje` | tonelaje PK, precio_salida, precio_km, precio_hora |
| Cliente | `Cliente` | NIF, nombre, dirección, teléfono |
| Aviso de servicio de grúa | `Aviso` | numerado anualmente |
| Diario de Servicios (informe) | NO se modela como clase persistente | se genera dinámicamente a partir de avisos |
| Albarán de Trabajo | `Albaran` | datos reales tras servicio (sustituye/extiende al aviso) |
| Asignación diaria conductor↔grúa | `AsignacionDiaria` | fecha + grúa + conductor |
| Factura (a cliente) | `Factura` | numerada anualmente, mensual por cliente |
| Acreedor (mecánico / proveedor) | `Acreedor` | NIF, nombre |
| Factura de gasto (mantenimiento) | `GastoMantenimiento` | acreedor + grúa + concepto + importe |
| Gasto combustible | `GastoCombustible` | conductor + grúa + fecha + importe |
| Dieta del conductor | `Dieta` | conductor + fecha + concepto + importe |

### 3.2 Decisiones de modelado

- **`Aviso` vs `Albaran`**: el enunciado dice "el aviso ahora ya se convierte en albarán" → se modelan como **una sola entidad `Aviso/Albaran`** con un atributo `estado` (pendiente / completado / facturado / pagado) y campos para datos reales (`horas_reales`, `kms_reales`). Alternativa más rigurosa: dos clases con generalización, pero el estilo AFG prefiere fusión.
- **`Diario de Servicios`**: no es persistente; es un informe derivable. **NO se modela** como clase.
- **`AsignacionDiaria`** (asociativa conductor↔grúa+fecha): necesaria porque "durante el mismo día el mismo conductor va a ser asignado a la misma grúa" → entidad asociativa con `(fecha, matricula_grua)` PK y `NIF_conductor` FK.
- **`TarifaTonelaje`** como entidad: el precio depende del tonelaje → se centraliza para evitar duplicidad.
- **Acreedores y proveedores**: el enunciado los trata juntos ("mecánicos y proveedores de suministros") → una sola entidad `Acreedor`.
- **`GastoMantenimiento`, `GastoCombustible`, `Dieta`**: tres entidades separadas porque tienen estructura distinta (acreedor vs conductor) y consultas independientes.
- **Facturación a cliente vs facturación de gastos**: dos entidades distintas (`Factura` y `GastoMantenimiento`).
- **`LineaFactura`**: cada factura tiene varios albaranes → asociativa `LineaFactura(num_factura, cod_aviso)`.

### 3.3 Clases finales (11)

1. `Grua` (matricula PK, tonelaje FK)
2. `TarifaTonelaje` (tonelaje PK)
3. `Conductor` (NIF_cond PK)
4. `Cliente` (NIF_cli PK)
5. `Aviso` (cod_aviso PK [num_anual], NIF_cli FK, matricula FK)
6. `AsignacionDiaria` (fecha + matricula PK, NIF_cond FK)
7. `Factura` (num_factura PK [num_anual], NIF_cli FK)
8. `LineaFactura` (num_factura + cod_aviso PK)
9. `Acreedor` (NIF_acre PK)
10. `GastoMantenimiento` (num_gasto PK, NIF_acre FK, matricula FK)
11. `GastoCombustible` (id_repostaje PK, NIF_cond FK, matricula FK)
12. `Dieta` (id_dieta PK, NIF_cond FK)

→ 12 clases (10 entidades + 2 asociativas: `AsignacionDiaria`, `LineaFactura`). Es lo natural para este dominio; la profesora valoraría la cobertura completa.

### 3.4 Asociaciones (12)

1. `TarifaTonelaje → Grua` (1..*)
2. `Cliente → Aviso` (0..*)
3. `Grua → Aviso` (0..*)
4. `Aviso → AsignacionDiaria` (... no, AsignacionDiaria es por fecha+grua, no por aviso) — revisar
5. `Conductor → AsignacionDiaria` (0..*)
6. `Grua → AsignacionDiaria` (0..*)
7. `Cliente → Factura` (1..*)
8. `Factura → LineaFactura` (1..*)
9. `Aviso → LineaFactura` (0..1) — cada aviso facturado aparece como línea
10. `Grua → GastoMantenimiento` (0..*)
11. `Acreedor → GastoMantenimiento` (0..*)
12. `Grua → GastoCombustible` (0..*)
13. `Conductor → GastoCombustible` (0..*)
14. `Conductor → Dieta` (0..*)

→ ~13 asociaciones.

### 3.5 Vista Lógica: proceso "Seguimiento de una solicitud de servicio"

Pasos (extraídos del enunciado, sección "Seguimiento de una solicitud de servicio"):
1. Empleado entra al sistema (login).
2. Registra cliente si nuevo, o lo busca si existe.
3. Da de alta un nuevo presupuesto (introduce datos: lugar, descripción, grúa propuesta, conductor, fecha/hora, horas+km estimados).
4. Sistema NO guarda el presupuesto (solo el aviso si se acepta).
5. Marca presupuesto como aceptado → genera Aviso de servicio (numerado anualmente).
6. Muestra confirmación del aviso creado.

Páginas cliente:
- `Menu Empleado`
- `intro datos cliente nuevo / buscar cliente`
- `mostrar lista clientes`
- `intro datos presupuesto`
- `mostrar presupuesto preview` (con importe estimado)
- `mensaje presupuesto rechazado` / `mostrar aviso creado`

Páginas servidor:
- `validar empleado`
- `consultar/registrar cliente`
- `calcular presupuesto` (con tarifas)
- `crear aviso de servicio`

Link parameters:
- `cliente sel`
- `presupuesto borrador`
- `aviso creado`

## 4. Conteo esperado

| Diagrama | Clases | Asociaciones |
|---|---|---|
| BD | **12** (10 entidades + 2 asociativas) | **~13** |
| VL | ~22 semánticas | ~18 relaciones |

## 5. Archivos

- [01-bd.puml](01-bd.puml)
- [02-vista-logica.puml](02-vista-logica.puml)
