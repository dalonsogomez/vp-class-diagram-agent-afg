# 98 · Guion de sesión Computer Use — Visual Paradigm AFG

> Objetivo: convertir el análisis en una demostración guiada. Codex mueve el
> cursor por Visual Paradigm como lo haría un alumno, señala cada clase y cada
> asociación, y narra por qué la profesora tomó esa decisión UML.

Este guion complementa a `97-mapa-clics-computer-use.md`: el mapa da el orden y
las coordenadas; este documento da la narración y las comprobaciones.
Antes de empezar, pasar el gate de visibilidad descrito en
`99-evidencia-ui-computer-use-2026-05-22.md`.

## 1. Prompt de arranque

```text
@Computadora abre Visual Paradigm nativo y carga Gestion_BDBIblio.
No modifiques el proyecto. Recorre visualmente los diagramas BD gest BDBiblio y
vista LÓGICO Gestión TablaREfMbro. Para cada clase y cada asociación, mueve el
cursor, haz clic si es seguro, explica qué propiedad se comprueba y justifica
la decisión desde el enunciado y el estilo AFG. Si VP no expone la propiedad por
UI, dilo y contrasta con el export JSON/spec.
```

## 2. Reglas de ejecución

| Regla | Aplicación práctica |
|---|---|
| No editar | No mover cajas, no guardar, no cambiar estilo ni propiedades. |
| Una acción por elemento | Clase: centro de caja. Asociación: centro del conector y luego extremos. |
| Evidencia separada | Cursor/UI para ubicar; JSON/spec para propiedades finas si VP no las expone. |
| Narración breve | `Qué señalo -> qué compruebo -> por qué existe -> regla AFG`. |
| Ritmo docente | No leer todos los atributos si no aportan; insistir en PK/FK, estereotipo y multiplicidad. |

Frase obligatoria cuando el clic no permite abrir propiedades:

```text
Esto lo señalo visualmente en el lienzo; la propiedad fina queda verificada por
el export de Visual Paradigm y por la spec canónica.
```

## 3. Protocolo por tipo de elemento

### Clase BD

1. Mover el cursor al centro de la clase.
2. Clicar la caja.
3. Si Visual Paradigm responde, abrir `Open Specification`.
4. Decir si es entidad persistente o asociativa.
5. Señalar PK con fondo blanco y FK en rojo.
6. Recordar que en BD no hay estereotipos WAE ni pantallas.

### Asociación BD

1. Mover el cursor al centro del conector.
2. Clicar el conector.
3. Mover cerca del extremo origen y destino.
4. Narrar multiplicidad, navegabilidad y ausencia de aggregation.
5. Justificar la relación de negocio.

### Clase Vista Lógica

1. Mover el cursor al centro de la clase.
2. Leer estereotipo: `página cte`, `página servidor`, `formulario HTML` o `link parameter`.
3. Explicar su papel en el proceso Gestión Tabla Ref Mbro.
4. Si no tiene estereotipo, tratarla como fila de datos repetida del listado.

### Relación Vista Lógica

1. Clicar centro del conector.
2. Revisar si es `link`, `submit`, `build`, shared aggregation o composite.
3. Explicar qué evento web representa: navegar, enviar formulario, construir respuesta, contener formulario o repetir filas.

## 4. Guion BD

### Clases

| Secuencia | Elemento | Qué decir |
|---|---|---|
| C01 | `Linea_factura` | Clase asociativa: una factura se descompone en líneas que referencian contratos. PK compuesta `num_fact + id_contrato`. |
| C02 | `Factura` | Cabecera persistente de la facturación mensual; contiene número, fecha e importe. |
| C03 | `BD_Biblio` | Base bibliográfica contratada por universidades; PK `id_bd`, precio y tema salen del enunciado. |
| C04 | `Universidad` | Cliente institucional; se conserva código, nombre y responsable. |
| C05 | `Contrato` | Materializa que una universidad contrata una base. Tiene FKs a `Universidad` y `BD_Biblio` y fechas. |
| C06 | `Referencia_biblio` | Referencia almacenada dentro de una base bibliográfica; FK `id_bd`. |
| C07 | `Miembro_Uni` | Usuario miembro de una universidad; FK `id_uni`, credenciales y datos de contacto. |
| C08 | `EntradaTabla_ref` | Clase asociativa de tabla personal: miembro + referencia. PK compuesta `id_ref + NIF_mbro`. |

### Asociaciones

| Secuencia | Asociación | Narración mínima |
|---|---|---|
| R01 | `Universidad -> Contrato` | Una universidad puede tener varios contratos. En AFG la multiplicidad se muestra en destino: `1..*`. |
| R02 | `BD_Biblio -> Contrato` | Una base puede aparecer en cero o muchos contratos: `0..*`. |
| R03 | `BD_Biblio -> Referencia_biblio` | Una base contiene una o más referencias: `1..*`. |
| R04 | `Universidad -> Miembro_Uni` | Una universidad puede tener muchos miembros registrados: `0..*`. |
| R05 | `Factura -> Linea_factura` | Una factura agrupa líneas, pero en BD AFG se mantiene como asociación simple, no composición. |
| R06 | `Contrato -> Linea_factura` | Cada línea factura un contrato concreto. |
| R07 | `Referencia_biblio -> EntradaTabla_ref` | Una referencia puede aparecer en tablas personales de muchos miembros. |
| R08 | `Miembro_Uni -> EntradaTabla_ref` | Un miembro puede guardar muchas referencias en su tabla personal. |

Regla de cierre del BD: todas las asociaciones son simples, sin estereotipo y
sin aggregation. Las clases son datos persistentes, no navegación web.

## 5. Guion Vista Lógica

### Clases y páginas

| Secuencia | Elemento | Tipo | Qué decir |
|---|---|---|---|
| C01 | `Menu Entrada Mbro` | `página cte` | Entrada visual del proceso; permite elegir miembro existente o nuevo. |
| C02 | `mbro existente` | `página cte` | Pantalla que contiene el formulario de acceso. |
| C03 | `mbro nuevo` | `página cte` | Pantalla que contiene el formulario de alta. |
| C04 | `intro_user_clave_mbro` | `formulario HTML` | Transporta usuario y clave hacia validación. |
| C05 | `dat_mbro_nuevo` | `formulario HTML` | Transporta datos de alta de miembro. |
| C06 | `validar mbro` | `página servidor` | Valida credenciales y decide error o acceso a la tabla. |
| C07 | `mbro seleccionado` | `link parameter` | Lleva `NIF_mbro` e `id_uni` hacia la consulta de tabla. |
| C08 | `registrar mbro` | `página servidor` | Registra miembro nuevo o produce mensajes de error. |
| C09 | `mensaje mbro existe` | `página cte` | Respuesta de error si el miembro ya existe. |
| C10 | `mensaje mbro incorrecto` | `página cte` | Respuesta de credenciales incorrectas. |
| C11 | `mostrar user clave mbro` | `página cte` | Muestra credenciales generadas tras alta correcta. |
| C12 | `mensaje_uni_incorrecta` | `página cte` | Respuesta si la universidad no es válida. |
| C13 | `Consultar Ref Tabal Mbro` | `página servidor` | Recupera referencias guardadas del miembro. |
| C14 | `Menu Opc Tabla Mbros` | `página cte` | Pantalla de operaciones sobre la tabla personal. |
| C15 | `uni mbro` | `link parameter` | Lleva `id_uni` y `NIF_mbro` para consultar bases contratadas. |
| C16 | `mostrar listado ref Tabla Mbro` | `página cte` | Lista referencias actuales del miembro. |
| C17 | `ref_baja` | `link parameter` | Lleva `id_ref` y `NIF_mbro` para eliminar una referencia. |
| C18 | `datos referencia Tabla Mbro` | fila de datos | Fila repetida dentro del listado de referencias guardadas. |
| C19 | `consultar bd Uni Mbro` | `página servidor` | Consulta bases contratadas por la universidad del miembro. |
| C20 | `Consultar Ref Baja` | `página servidor` | Recupera la referencia elegida antes de confirmar baja. |
| C21 | `mostrar ref baja Tabla` | `página cte` | Muestra la referencia que se va a eliminar. |
| C22 | `mostrar listado bd uni mbro` | `página cte` | Lista las bases disponibles para la universidad. |
| C23 | `bd uni mbro` | `link parameter` | Lleva `id_bd` y `NIF_mbro` para consultar referencias de una base. |
| C24 | `datos bd uni mbro` | fila de datos | Fila repetida de base contratada. |
| C25 | `confirmar baja` | `formulario HTML` | Envía la confirmación de eliminación. |
| C26 | `consultar ref bd uni mbro` | `página servidor` | Consulta referencias de la base seleccionada. |
| C27 | `eliminarRef Tabla` | `página servidor` | Ejecuta la baja de la referencia en la tabla personal. |
| C28 | `mostrar listado ref  bd uni mbro` | `página cte` | Lista referencias disponibles para alta. |
| C29 | `dato ref bd uni mbro` | fila de datos | Fila repetida de referencia disponible en una base. |
| C30 | `ref_alta Tabla` | `link parameter` | Lleva `id_ref` y `NIF_mbro` para añadir a tabla personal. |
| C31 | `registrar ref alta tabla Ref Mbro` | `página servidor` | Registra la referencia elegida en la tabla del miembro. |

### Relaciones

| Secuencia | Relación | Tipo que debe narrarse |
|---|---|---|
| R01 | `Menu Entrada Mbro -> mbro existente` | `link`: el usuario elige acceso existente. |
| R02 | `Menu Entrada Mbro -> mbro nuevo` | `link`: el usuario elige alta. |
| R03 | `mbro existente -> intro_user_clave_mbro` | Shared aggregation: la página contiene el formulario. |
| R04 | `mbro nuevo -> dat_mbro_nuevo` | Shared aggregation: la página contiene el formulario de alta. |
| R05 | `intro_user_clave_mbro -> validar mbro` | `submit`: envío de credenciales. |
| R06 | `validar mbro -> mensaje mbro incorrecto` | `build`: el servidor construye error. |
| R07 | `validar mbro -> Consultar Ref Tabal Mbro` | Paso servidor-servidor con parámetro de miembro seleccionado. |
| R08 | `validar mbro -> Menu Entrada Mbro` | `link`: vuelta al menú si procede. |
| R09 | `dat_mbro_nuevo -> registrar mbro` | `submit`: envío de datos de alta. |
| R10 | `registrar mbro -> mensaje mbro existe` | `build`: error por duplicado. |
| R11 | `registrar mbro -> mostrar user clave mbro` | `build`: alta correcta con credenciales. |
| R12 | `mostrar user clave mbro -> intro_user_clave_mbro` | `link`: permite entrar con las credenciales generadas. |
| R13 | `Consultar Ref Tabal Mbro -> mostrar listado ref Tabla Mbro` | `build`: servidor construye listado de tabla. |
| R14 | `mostrar listado ref Tabla Mbro -> datos referencia Tabla Mbro` | Composite: la página está compuesta por filas de referencias. |
| R15 | `mostrar listado ref Tabla Mbro -> Menu Opc Tabla Mbros` | `link`: pasa a opciones de gestión. |
| R16 | `Menu Opc Tabla Mbros -> Consultar Ref Baja` | Selección de baja con `ref_baja`. |
| R17 | `Consultar Ref Baja -> mostrar ref baja Tabla` | `build`: muestra referencia a eliminar. |
| R18 | `mostrar ref baja Tabla -> confirmar baja` | Shared aggregation: página contiene formulario de confirmación. |
| R19 | `confirmar baja -> eliminarRef Tabla` | `submit`: confirmación hacia servidor. |
| R20 | `Menu Opc Tabla Mbros -> consultar bd Uni Mbro` | Selección de alta/consulta con `uni mbro`. |
| R21 | `consultar bd Uni Mbro -> mostrar listado bd uni mbro` | `build`: servidor construye listado de BDs contratadas. |
| R22 | `mostrar listado bd uni mbro -> datos bd uni mbro` | Composite: filas de bases contratadas. |
| R23 | `mostrar listado bd uni mbro -> consultar ref bd uni mbro` | Selección de BD con `bd uni mbro`. |
| R24 | `consultar ref bd uni mbro -> mostrar listado ref  bd uni mbro` | `build`: servidor construye listado de referencias. |
| R25 | `mostrar listado ref  bd uni mbro -> dato ref bd uni mbro` | Composite: filas de referencias disponibles. |
| R26 | `mostrar listado ref  bd uni mbro -> registrar ref alta tabla Ref Mbro` | Selección de referencia con `ref_alta Tabla`. |
| R27 | `registrar mbro -> mensaje_uni_incorrecta` | `build`: error de universidad inválida. |

### Link parameters

| Clase | Atributos | Relación que justifica |
|---|---|---|
| `mbro seleccionado` | `NIF_mbro`, `id_uni` | `validar mbro -> Consultar Ref Tabal Mbro` |
| `uni mbro` | `id_uni`, `NIF_mbro` | `Menu Opc Tabla Mbros -> consultar bd Uni Mbro` |
| `ref_baja` | `id_ref`, `NIF_mbro` | `Menu Opc Tabla Mbros -> Consultar Ref Baja` |
| `bd uni mbro` | `id_bd`, `NIF_mbro` | `mostrar listado bd uni mbro -> consultar ref bd uni mbro` |
| `ref_alta Tabla` | `id_ref`, `NIF_mbro` | `mostrar listado ref  bd uni mbro -> registrar ref alta tabla Ref Mbro` |

## 6. Cierre para el alumno

La conclusión que debe quedar clara es:

1. El BD responde a **qué datos persisten**: entidades, claves y asociaciones.
2. La Vista Lógica responde a **cómo se ejecuta un proceso web**: páginas, formularios, servidores, listados y parámetros de enlace.
3. El estilo AFG no se copia solo por apariencia; se reproduce porque cada clase y cada relación se justifica desde el enunciado.
4. Computer Use ayuda a seguir el razonamiento en pantalla, pero la propiedad fina se prueba con export/spec cuando la UI Java de VP no la expone.
