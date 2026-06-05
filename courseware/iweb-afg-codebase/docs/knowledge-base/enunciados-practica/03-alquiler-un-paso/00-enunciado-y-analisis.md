# 03 · Alquiler a un paso — Plataforma alquiler de inmuebles

> Modelado Web. Plataforma estilo Airbnb que conecta propietarios e inquilinos.

## 1. Resumen ejecutivo

Plataforma que conecta **propietarios** (que ofrecen **inmuebles** con fotos, características, precio diario/mensual) con **inquilinos / clientes**. Permite consultar, reservar, aceptar/rechazar, valorar tras la estancia (puntuación + comentario) con visibilidad pública (opiniones sobre inmuebles) o privada (opiniones sobre inquilinos para otros propietarios).

## 2. Apartados pedidos

| Apartado | Puntos | Entregable |
|---|---|---|
| Diagrama de casos de uso (perfil cliente) | 2,0 | **Casos de uso** |
| Modelado completo de la **base de datos** | **3,0** | **BD** ← se modela aquí |
| Diagrama de actividades del proceso de alquiler | 2,0 | **Actividades** |
| **Vista lógica** asociada al diagrama de actividades anterior | **3,0** | **VL** ← se modela aquí |

> Nota: hay que sacar **≥ 4,5 puntos** para hacer media → este examen pesa fuerte.

## 3. Análisis Abbott

### 3.1 Sustantivos persistentes → clases BD

| Sustantivo | Decisión | Razón |
|---|---|---|
| Propietario | `Propietario` | Datos personales + credenciales |
| Inmueble | `Inmueble` | Código, fotos, características, precio día/mes |
| Cliente / Inquilino | `Inquilino` | Datos personales + credenciales |
| Foto | `Foto` (entidad débil con FK a Inmueble) | Multivaluado |
| Servicio (que ofrece el inmueble) | `Servicio` o atributo multivaluado | Se simplifica como atributo string |
| Reserva / Solicitud de alquiler | `Alquiler` | Código, fechas, importe, estado |
| Opinión del inquilino sobre inmueble | `OpinionInmueble` (asociativa con `Alquiler`) | Comentario + puntuación, pública |
| Opinión del propietario sobre inquilino | `OpinionInquilino` (asociativa con `Alquiler`) | Comentario + puntuación, privada |

### 3.2 Decisiones de modelado

- **Estados de alquiler**: pendiente_confirmacion / confirmado / rechazado / finalizado. Atributo `Alquiler.estado` + `fecha_decision`.
- **Las dos opiniones** son entidades separadas porque tienen visibilidad diferente (pública vs privada) y semántica diferente (sobre inmueble vs sobre persona). Ambas se asocian a un mismo `Alquiler`.
- **`Foto`** como entidad para soportar fotos múltiples. Si el enunciado quisiera simplificar, sería `url_foto` multivaluado.
- **Servicios** del inmueble: se modela como atributo string `Inmueble.servicios` (lista descriptiva). No vale la pena entidad propia porque no se buscan/filtran.

### 3.3 Clases finales (7)

1. `Propietario` (id_propietario PK)
2. `Inquilino` (id_inquilino PK)
3. `Inmueble` (cod_inmueble PK, id_propietario FK)
4. `Foto` (id_foto PK, cod_inmueble FK)
5. `Alquiler` (cod_alquiler PK, cod_inmueble FK, id_inquilino FK)
6. `OpinionInmueble` (cod_alquiler PK+FK)
7. `OpinionInquilino` (cod_alquiler PK+FK)

### 3.4 Asociaciones (6)

1. `Propietario → Inmueble` (1..*)
2. `Inmueble → Foto` (1..*)
3. `Inmueble → Alquiler` (0..*)
4. `Inquilino → Alquiler` (0..*)
5. `Alquiler → OpinionInmueble` (0..1)
6. `Alquiler → OpinionInquilino` (0..1)

### 3.5 Vista Lógica: proceso "alquiler de un inmueble por cliente"

Pasos:
1. Inquilino consulta listado de inmuebles públicos.
2. Selecciona inmueble → ve detalles (con opiniones públicas).
3. Para reservar debe estar validado (si no, registro + login).
4. Introduce fechas entrada/salida.
5. Sistema comprueba disponibilidad.
6. Si disponible → muestra importe → registra como pendiente_confirmacion.
7. En paralelo: notifica al propietario.
8. Propietario consulta opiniones privadas de otros propietarios sobre el inquilino.
9. Propietario acepta o rechaza.
10. Notifica al inquilino la decisión.

## 4. Conteo esperado

| Diagrama | Clases | Asociaciones |
|---|---|---|
| BD | **7** | **6** |
| VL | ~25 semánticas | ~20 relaciones |

## 5. Archivos

- [01-bd.puml](01-bd.puml)
- [02-vista-logica.puml](02-vista-logica.puml)
- [03-casos-uso-cliente.puml](03-casos-uso-cliente.puml)
- [04-actividades.puml](04-actividades.puml)
