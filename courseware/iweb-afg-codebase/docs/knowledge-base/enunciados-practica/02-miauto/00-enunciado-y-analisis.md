# 02 · ASEGURADORA MiAuto

> Examen 18 enero 2024. Compañía aseguradora de vehículos.

## 1. Resumen ejecutivo

Aseguradora que gestiona pólizas sobre vehículos de distintos tipos. Para cada póliza: un vehículo, un tomador (asegurado), un tipo de seguro (con/sin franquicia) y una cuenta bancaria para el cobro. Anualmente se factura. Se puede cancelar.

## 2. Apartados pedidos

| Apartado | Puntos | Entregable |
|---|---|---|
| a) Diagrama de Clases de la **Base de Datos** | 5,0 (toda asig.) / 3,5 (modelado web) | **BD** ← se modela aquí |
| b) Diagramas de **actividades** del proceso "contratación de nueva póliza" | 3,0 | **Actividades** |
| c) **Vista lógica** del proceso "contratación de nueva póliza" | 5,0 / 3,5 | **VL** ← se modela aquí |

Alumnos con toda la asignatura pendiente: solo a) y c).

## 3. Análisis Abbott

### 3.1 Sustantivos persistentes → clases BD

| Sustantivo | Decisión | Razón |
|---|---|---|
| Compañía aseguradora | sistema | no clase |
| Póliza | `Poliza` | número, fecha, precio anual, cuenta bancaria |
| Vehículo | `Vehiculo` | tipo, marca, modelo, cilindrada, matrícula |
| Tipo de vehículo | atributo `Vehiculo.tipo` (moto, automóvil, camión, autobús) | discriminador |
| Tomador / Asegurado | `Asegurado` | NIF, nombre, dirección, teléfono, email |
| Carné de conducir | `Carne` | clase (B1, B2…), fecha expedición, fecha caducidad |
| Tipo de seguro | `TipoSeguro` | código, nombre, condiciones |
| Franquicia | `Franquicia` | atributo de Poliza (cuantía cuando tipo es "todo riesgo con franquicia") |
| Factura | `Factura` | número, fecha, importe, NIF asegurado |
| Cuenta bancaria | atributo `Poliza.cuenta_bancaria` | — |

### 3.2 Decisiones de modelado

- **`Carne`** como entidad: el enunciado dice "anotando para cada uno además de su clase, fecha de expedición y caducidad" → multivaluado, entidad propia con FK a Asegurado.
- **`Franquicia`** como atributo de `Poliza`: "la franquicia es particular para cada póliza". Si fuera entidad reutilizable habría tipos de franquicia, pero el enunciado dice "particular para cada póliza" → atributo `Poliza.franquicia_importe` (nullable).
- **`TipoSeguro`** como entidad: "la compañía mantiene actualizados los tipos de seguros" → entidad.
- **Cancelación**: el enunciado dice "se puede cancelar una póliza". Modelado como atributo `Poliza.estado` (activa/cancelada) + `fecha_cancelacion` nullable.
- **Renovación anual con actualización de precio**: el precio anual está en `Poliza` y se actualiza en cada anualidad. No hay tabla histórica explícita (simplificación). Cada factura mantiene el importe del año correspondiente.

### 3.3 Clases finales (6)

1. `Asegurado` (NIF_aseg)
2. `Carne` (id_carne, NIF_aseg FK)
3. `Vehiculo` (matricula)
4. `TipoSeguro` (cod_tipo_seg)
5. `Poliza` (num_poliza)
6. `Factura` (num_factura)

Asociaciones N:M con atributos propios → no aparecen aquí (las relaciones Vehículo-Asegurado son 1:N por póliza directa).

Total: **6 clases persistentes** (la profesora puede aceptar bajar a 5 si simplifica `Carne` como string multilínea).

### 3.4 Asociaciones (6)

1. `Asegurado → Carne` (0..*)
2. `Asegurado → Poliza` (0..*) — el tomador puede tener varias pólizas
3. `Vehiculo → Poliza` (1..*) — un vehículo puede tener varias pólizas (renovaciones)
4. `TipoSeguro → Poliza` (0..*)
5. `Poliza → Factura` (1..*)
6. `Asegurado → Factura` (1..*) — redundante? la factura es del asegurado vía póliza. Mantenemos para facilitar consultas.

### 3.5 Vista Lógica: proceso "contratación de nueva póliza"

Pasos del enunciado:
1. Validarse como tomador o registrar si no existe (form datos personales + clave).
2. Introducir datos del vehículo.
3. Elegir tipo de seguro.
4. Si "todo riesgo con franquicia" → elegir tipo de franquicia.
5. Introducir número de cuenta para cobro.
6. Mostrar importe, confirmar.
7. Registrar póliza + emitir factura + enviar factura por email.

#### Páginas cliente (≈10)
- `Menu Contratar Poliza`
- `tomador existente` / `tomador nuevo`
- `mensaje login incorrecto` / `mensaje email enviado factura`
- `intro datos vehiculo` (página contenedora)
- `seleccionar tipo seguro` (página contenedora con listado de TiposSeguro)
- `seleccionar franquicia` (solo si tipo = "todo riesgo con franquicia")
- `intro cuenta bancaria`
- `mostrar importe y confirmar`
- `mostrar factura emitida`

#### Formularios HTML (≈6)
- `intro_user_clave_aseg` (user, clave)
- `dat_aseg_nuevo` (NIF, nombre, dir, tlf, email, carnés, clave)
- `dat_vehiculo` (tipo, marca, modelo, cilindrada, matrícula)
- `select_tipo_seguro` (cod_tipo_seg)
- `select_franquicia` (importe_franquicia)
- `dat_cuenta` (num_cuenta)
- `confirmar_contratacion` (acepta_si_no)

#### Páginas servidor (≈6)
- `validar tomador`
- `registrar tomador`
- `registrar vehiculo`
- `consultar tipos seguro`
- `calcular precio`
- `registrar poliza` (incluye emitir factura + enviar email)

#### Link parameters (≈5)
- `tomador seleccionado` (NIF_aseg)
- `vehiculo seleccionado` (matricula, NIF_aseg)
- `tipo seguro elegido` (cod_tipo_seg, matricula, NIF_aseg)
- `franquicia elegida` (importe_franquicia, cod_tipo_seg, matricula, NIF_aseg)
- `nueva poliza` (num_poliza)

## 4. Conteo esperado

| Diagrama | Clases | Asociaciones |
|---|---|---|
| BD | **6** | **6** |
| VL | ~27 semánticas | ~22 relaciones |

## 5. Archivos

- [01-bd.puml](01-bd.puml)
- [02-vista-logica.puml](02-vista-logica.puml)
- [03-actividades.puml](03-actividades.puml)
