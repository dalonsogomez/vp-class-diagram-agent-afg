# 05 · Departamento RRII — Becas Erasmus UPSA

> Enunciado adicional ("Más enunciados para practicar PUD con UML"). Gestión integral de los contratos Erasmus, convenios departamentales, plazas, solicitudes, alumnos, profesores y plan de convalidaciones.

## 1. Resumen ejecutivo

El servicio de Relaciones Internacionales (RRII) de la UPSA gestiona los contratos Erasmus que se firman anualmente con otras universidades europeas. Cada **contrato** se firma a nivel de universidad pero contiene varios **convenios** (uno por departamento de la universidad europea con su contraparte facultad UPSA). Las plazas se publican, alumnos y profesores solicitan, se aceptan algunas. Cada **facultad UPSA** tiene un **coordinador Erasmus**. Para alumnos se diseña un **plan de convalidaciones** (asignaturas equivalentes UPSA ↔ asignaturas universidad destino) y al final se registran las notas. Para profesores se registra fecha, duración, horas docencia, gastos.

## 2. Apartados pedidos

El enunciado no lista apartados explícitos (es enunciado de práctica). Por convención AFG:

| Apartado | Entregable |
|---|---|
| BD del sistema | **BD** ← se modela aquí |
| Vista lógica de algún proceso | **VL del proceso "Diseño del plan de convalidaciones de un alumno Erasmus"** ← se modela aquí (es uno de los procesos pedidos como informe coordinador y el más rico en interacción) |

## 3. Análisis Abbott

### 3.1 Sustantivos persistentes

| Sustantivo | Decisión | Razón |
|---|---|---|
| Universidad europea | `UniversidadEuropea` | código CEE PK, nombre, responsable RRII (nombre, tlf, email) |
| Departamento de universidad europea | `DepartamentoEuropeo` | id, nombre, coordinador, email, dir, tlf |
| Facultad UPSA | `FacultadUPSA` | id, nombre |
| Coordinador Erasmus UPSA | `CoordinadorUPSA` | id, nombre, email, extensión, facultad FK |
| Contrato Erasmus | `Contrato` | numerado por año, fecha firma, universidad europea FK |
| Convenio (dentro de un contrato) | `Convenio` | contrato FK, depto europeo FK, facultad UPSA FK, num_plazas_alumnos, num_plazas_profesores, duracion_meses |
| Solicitud (de alumno o profesor) | `SolicitudAlumno` y `SolicitudProfesor` (dos entidades) | aceptada / pendiente |
| Plaza ofertada | atributo `Convenio.num_plazas_*` | no entidad separada |
| Alumno Erasmus | `AlumnoErasmus` | num_expediente PK, nombre, email, curso, especialidad |
| Profesor Erasmus | `ProfesorErasmus` | id PK, nombre, fecha viaje, duración, horas docencia, gastos |
| Plan de convalidaciones | `PlanConvalidaciones` | alumno + convenio. Contiene asignaturas |
| Asignatura UPSA | `AsignaturaUPSA` | cod, nombre |
| Asignatura universidad destino | `AsignaturaDestino` | cod, nombre, depto europeo FK |
| Equivalencia (línea del plan) | `LineaPlan` | plan FK, asig UPSA, asig destino, nota_destino, nota_UPSA |

### 3.2 Decisiones de modelado

- **`Contrato` vs `Convenio`**: ambos persisten, relacionados 1:N (un contrato → muchos convenios). El convenio liga a un depto europeo concreto y a una facultad UPSA concreta.
- **`SolicitudAlumno` vs `AlumnoErasmus`**: se distinguen porque solo las **aceptadas** se guardan como `AlumnoErasmus`. Para no duplicar, se opta por **una entidad `Solicitud`** con un atributo `aceptada` (booleano) y un FK opcional a `AlumnoErasmus`. Pero más limpio: `AlumnoErasmus` es la entidad real (solo aceptados) y la solicitud rechazada no se guarda (el enunciado dice "se determinan cuales se aceptan y estas son de las que se guarda constancia").
- **Idem para profesores**: solo aceptados.
- **`PlanConvalidaciones`**: una sola entidad por alumno aceptado para un convenio dado (1:1 con `AlumnoErasmus.solicitud`).
- **`LineaPlan`**: asociativa entre `PlanConvalidaciones`, `AsignaturaUPSA` y `AsignaturaDestino`. PK compuesta.
- **Coordinador UPSA** es entidad porque tiene datos propios (nombre, email, extensión); además 1:1 con `FacultadUPSA`.

### 3.3 Clases finales (12)

1. `UniversidadEuropea` (cod_uni PK)
2. `DepartamentoEuropeo` (id_depto PK, cod_uni FK)
3. `FacultadUPSA` (cod_fac PK)
4. `CoordinadorUPSA` (id_coord PK, cod_fac FK)
5. `Contrato` (num_contrato PK [anual], cod_uni FK)
6. `Convenio` (id_convenio PK, num_contrato FK, id_depto FK, cod_fac FK)
7. `AlumnoErasmus` (num_expediente PK, id_convenio FK)
8. `ProfesorErasmus` (id_profesor PK, id_convenio FK)
9. `PlanConvalidaciones` (id_plan PK, num_expediente FK)
10. `AsignaturaUPSA` (cod_asig_upsa PK, cod_fac FK)
11. `AsignaturaDestino` (cod_asig_dest PK, id_depto FK)
12. `LineaPlan` (id_plan + cod_asig_upsa + cod_asig_dest PK)

→ 12 clases (11 entidades + 1 asociativa fuerte `LineaPlan`).

### 3.4 Asociaciones (~14)

1. `UniversidadEuropea → DepartamentoEuropeo` (1..*)
2. `FacultadUPSA → CoordinadorUPSA` (1..1)
3. `UniversidadEuropea → Contrato` (1..*)
4. `Contrato → Convenio` (1..*)
5. `DepartamentoEuropeo → Convenio` (0..*)
6. `FacultadUPSA → Convenio` (0..*)
7. `Convenio → AlumnoErasmus` (0..*)
8. `Convenio → ProfesorErasmus` (0..*)
9. `AlumnoErasmus → PlanConvalidaciones` (1..1)
10. `PlanConvalidaciones → LineaPlan` (1..*)
11. `AsignaturaUPSA → LineaPlan` (0..*)
12. `AsignaturaDestino → LineaPlan` (0..*)
13. `FacultadUPSA → AsignaturaUPSA` (1..*)
14. `DepartamentoEuropeo → AsignaturaDestino` (1..*)

### 3.5 Vista Lógica: proceso "Diseño del plan de convalidaciones"

Actor: coordinador Erasmus de la facultad UPSA (sesión iniciada).

Pasos:
1. Coordinador hace login.
2. Lista los alumnos aceptados de su facultad para el curso actual.
3. Selecciona un alumno.
4. Sistema muestra detalle del alumno + convenio (universidad destino, departamento).
5. Coordinador comienza a añadir líneas al plan: por cada asignatura UPSA en la que el alumno está matriculado, elige la asignatura equivalente en universidad destino.
6. Listado de asignaturas UPSA (filtrado por facultad del alumno) y listado de asignaturas del departamento europeo (filtrado por id_depto del convenio).
7. Guarda cada línea.
8. Una vez completo, marca plan como cerrado.
9. Posteriormente (otro flujo): introduce notas obtenidas en destino → sistema calcula notas equivalentes UPSA.

## 4. Conteo esperado

| Diagrama | Clases | Asociaciones |
|---|---|---|
| BD | **12** | **~14** |
| VL | ~22 semánticas | ~18 relaciones |

## 5. Archivos

- [01-bd.puml](01-bd.puml)
- [02-vista-logica.puml](02-vista-logica.puml)
