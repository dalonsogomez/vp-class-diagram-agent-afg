# Guia breve para defender los ajustes de la profesora

Fuente aplicada: nota de Granola "Revision de base de datos y vista logica - Erasmus y Servigrua".

## Idea general

La correccion de la profesora no cambia solo nombres o estetica. Cambia donde se guardan algunos datos:

- En BD solo se guardan entidades persistentes.
- En Vista Logica solo se modela un proceso concreto de uso.
- Si un dato es externo, calculado fuera o solo temporal, no se crea como tabla.
- Si una relacion N:M tiene datos propios, se convierte en tabla intermedia.

## Servigrua - Base de datos

### Cliente

Guarda los datos del cliente que solicita servicios. Se mantiene porque un mismo cliente puede tener varios servicios.

Asociacion: Cliente -> Servicio.
Un cliente puede tener varios servicios, por eso la relacion llega a Servicio con multiplicidad 0..*.

### TarifaTonelaje

Guarda las tarifas por tonelaje de la grua. Se mantiene porque es informacion estable de negocio y permite saber que precios corresponden a cada tipo de grua.

Asociacion: TarifaTonelaje -> Grua.
Una tarifa puede corresponder a muchas gruas del mismo tonelaje.

### Grua

Representa cada grua real de la empresa. Tiene matricula como identificador y referencia al tonelaje.

Asociaciones:

- Grua -> Servicio: una grua puede intervenir en muchos servicios.
- Grua -> FacturaMantenimiento: el mantenimiento sigue asociado directamente a la grua, porque la profesora confirmo que el mantenimiento es independiente del servicio.

### Conductor

Representa al trabajador que realiza servicios. Se mantiene porque cada servicio necesita saber que conductor lo atiende.

Asociacion: Conductor -> Servicio.
Un conductor puede realizar varios servicios.

### Servicio

Sustituye el papel central que antes tenia AvisoServicio. Es la entidad principal del trabajo realizado: cliente, grua, conductor, fecha, lugar, importe y estado.

La profesora indico que el punto real del proceso es datos_servicio y que el importe ya viene calculado y aceptado externamente. Por eso el presupuesto no se guarda como tabla.

Asociaciones:

- Cliente -> Servicio: cada servicio pertenece a un cliente.
- Grua -> Servicio: cada servicio usa una grua.
- Conductor -> Servicio: cada servicio lo atiende un conductor.
- FacturaCliente -> Servicio: una factura agrupa uno o varios servicios.
- Servicio -> Dieta: las dietas se imputan al servicio concreto.
- Servicio -> RecargaCombustible: el combustible se imputa al servicio concreto.

### FacturaCliente

Guarda la factura emitida al cliente. No se duplica el cliente aqui: se puede llegar al cliente por los servicios facturados.

Asociacion: FacturaCliente -> Servicio.
Una factura contiene uno o varios servicios.

### Acreedor

Representa proveedores o entidades a las que se pagan facturas de mantenimiento.

Asociacion: Acreedor -> FacturaMantenimiento.
Un acreedor puede emitir muchas facturas.

### FacturaMantenimiento

Guarda gastos de mantenimiento de gruas. Se mantiene ligada a Grua, no a Servicio, porque el mantenimiento no ocurre necesariamente dentro de un servicio.

Asociaciones:

- Acreedor -> FacturaMantenimiento.
- Grua -> FacturaMantenimiento.

### RecargaCombustible

Antes estaba asociada a conductor/grua. La profesora corrigio que debe depender del servicio.

Justificacion: el combustible es un gasto generado durante un servicio especifico. Por eso ahora tiene id_servicio como FK y se elimina la relacion directa Grua -> RecargaCombustible.

### Dieta

Antes dependia del conductor. La profesora corrigio que debe depender del servicio.

Justificacion: la dieta no se paga por existir el conductor, sino por un servicio concreto que genera ese gasto.

## Servigrua - Vista Logica

Proceso modelado: alta simplificada de solicitud/servicio de grua.

### Elementos principales

- Menu Solicitud Servicio: pantalla de entrada al proceso.
- solicitud servicio grua: pantalla donde se inicia la captura.
- datos servicio: formulario principal. Incluye NIF, nombre, telefono, descripcion, lugar, importe y seleccion de grua mediante desplegable.
- comprobar existencia cliente: pagina servidor que decide si el cliente ya existe.
- completar datos cliente: pantalla que aparece solo si faltan datos.
- datos cliente faltantes: formulario para completar nombre, direccion y telefono.
- actualizar datos cliente: servidor que registra o completa el cliente.
- alta servicio: servidor que crea el servicio.
- confirmacion servicio: pantalla final cuando se guarda correctamente.
- error alta servicio: pantalla de error si no se puede crear.

### Por que se elimina presupuesto

La profesora indico que el presupuesto es externo y no se almacena en BD. Por eso se eliminan generar_presupuesto, validar_presupuesto y aceptar_presupuesto.

El importe entra ya en datos servicio, porque el coste esta calculado y aceptado fuera del sistema.

### Por que la grua va en desplegable

La nota recomienda la alternativa del desplegable en el formulario principal. Evita crear pantallas de consulta y seleccion de gruas cuando el mismo dato se puede capturar en el formulario.

## Erasmus - Base de datos

### UniversidadEuropea

Guarda la universidad extranjera. Se mantiene como entidad porque una universidad puede tener contratos.

Asociacion: UniversidadEuropea -> Contrato.

### Contrato

Representa el acuerdo general con una universidad europea.

Asociacion: Contrato -> Convenio.
Un contrato puede tener varios convenios concretos.

### Convenio

Es una de las clases mas corregidas. Antes existia DepartamentoEuropeo como tabla separada. La profesora indico que eso creaba un bucle porque se podia llegar al convenio por mas de un camino.

Por eso los datos del departamento se mueven a Convenio: nombre del departamento, coordinador, email, telefono y direccion.

Asociaciones:

- Contrato -> Convenio.
- FacultadUPSA -> Convenio.
- Convenio -> AlumnoErasmus.
- Convenio -> Estancia.
- Convenio -> LineaPlan.

### FacultadUPSA

Representa la facultad interna de UPSA.

Asociaciones:

- FacultadUPSA -> CoordinadorUPSA.
- FacultadUPSA -> Convenio.
- FacultadUPSA -> AsignaturaUPSA.

### CoordinadorUPSA

Guarda el coordinador responsable en UPSA. Depende de la facultad.

### AlumnoErasmus

Representa el alumno que participa en Erasmus. Se vincula al convenio de destino.

Asociaciones:

- Convenio -> AlumnoErasmus.
- AlumnoErasmus -> LineaPlan.

### ProfesorErasmus

Representa al profesor que puede realizar movilidad.

La relacion directa con convenio se elimina porque la profesora indico que debe existir una tabla intermedia con datos propios.

Asociacion: ProfesorErasmus -> Estancia.

### Estancia

Nueva tabla intermedia entre profesor y convenio.

Justificacion: profesor-convenio es una relacion N:M, y ademas tiene datos propios: fechas, duracion del viaje, horas de docencia y gastos. Cuando una relacion tiene datos propios, no basta una asociacion directa.

Asociaciones:

- ProfesorErasmus -> Estancia.
- Convenio -> Estancia.

### AsignaturaUPSA

Guarda las asignaturas internas de UPSA. Se mantiene porque son asignaturas del sistema y se seleccionan desde listado.

Asociacion: AsignaturaUPSA -> LineaPlan.

### LineaPlan

Sustituye a PlanConvalidaciones y elimina AsignaturaDestino.

La profesora indico que la asignatura destino no se almacena como catalogo, porque es externa al sistema y se introduce manualmente. Por eso LineaPlan guarda:

- id_convenio
- num_expediente
- cod_asig_upsa
- nombre_asignatura_destino
- calificacion

Asociaciones:

- Convenio -> LineaPlan.
- AlumnoErasmus -> LineaPlan.
- AsignaturaUPSA -> LineaPlan.

## Erasmus - Vista Logica

Proceso modelado: registro de una linea del plan de estudios/convalidaciones de un alumno Erasmus.

### Flujo aplicado

1. buscar alumno: pantalla de busqueda.
2. criterios busqueda alumno: formulario con expediente, nombre, curso o especialidad.
3. consultar alumnos: servidor que busca coincidencias.
4. mostrar alumnos: listado de alumnos encontrados.
5. consultar detalle alumno: servidor que carga alumno y plan actual.
6. mostrar detalle alumno: pantalla con datos del alumno y plan actual.
7. consultar asig UPSA: servidor que obtiene asignaturas UPSA.
8. mostrar asignaturas UPSA: listado de asignaturas UPSA.
9. introducir asignatura destino: pantalla donde se introduce manualmente la asignatura destino.
10. datos asignatura destino: formulario, no consulta.
11. registrar linea plan: servidor que guarda la linea.
12. mensaje linea guardada: confirmacion y vuelta al detalle.

### Por que no hay AsignaturaDestino

La profesora indico que la asignatura destino es externa. No debe haber tabla ni consulta de asignaturas destino.

Por eso se usa un formulario con:

- datos ya conocidos: cod_asig_upsa, num_expediente, id_convenio
- dato manual: nombre_asignatura_destino
- dato de resultado: calificacion

### Por que se simplifica el plan

Antes habia PlanConvalidaciones y LineaPlan. La profesora pidio eliminar PlanConvalidaciones y usar directamente LineaPlan. Asi se evitan tablas intermedias que no aportan informacion propia.

## Frase corta para la profesora

"He corregido los diagramas para que la BD guarde solo lo persistente y para que la Vista Logica modele solo el proceso pedido. En Erasmus elimino tablas que generaban bucles o guardaban informacion externa, y en Servigrua muevo dietas y combustible al servicio porque son gastos de un servicio concreto. El presupuesto no aparece porque se calcula y acepta fuera del sistema."
