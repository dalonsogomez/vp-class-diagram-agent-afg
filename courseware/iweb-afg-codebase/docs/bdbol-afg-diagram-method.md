# BDBOL AFG: metodo de analisis de los dos diagramas

Este documento fija una forma repetible de analizar el ejemplo resuelto de
BDBOL/BDBiblio en Visual Paradigm. La entrega se centra solo en dos diagramas
del proyecto local:

- `BD gest BDBiblio`
- `vista LÓGICO Gestión TablaREfMbro`

Fuentes usadas:

- `<user-home>/Developer/vp codebase/Gestion_BDBIblio (todos los diagramas).vpp`
- `<user-home>/Developer/vp codebase/visual-paradigm-all-class-diagrams-export.json`
- `<user-home>/Developer/vp codebase/BD gest BDBiblio.png`
- `<user-home>/Developer/vp codebase/vista LÓGICO Gestión TablaREfMbro.png`
- `<user-home>/Developer/vp codebase/bd_bibloograficas_IWEB.pdf`
- `<user-home>/Developer/vp codebase/Tema3_ModeladoWeb_AFG.pdf`
- `<user-home>/Developer/vp codebase/Resumen_Modelado_WEB_final.pdf`
- `<user-home>/Developer/vp codebase/VP_Users_Guide.pdf`
- Skill local `iweb-class-diagrams-canon`, como memoria tecnica del canon de la profesora.

No se ha modificado ni guardado el `.vpp` original.

## Alcance real

La nota exacta de Granola `Modelado UML y BD para tres enunciados` no quedo
disponible como fuente local o conector accesible durante este trabajo. Por eso
la base canonica es el propio `.vpp`, el JSON exportado, los PNG/PDF exportados
y los documentos de clase locales.

Tampoco he usado WikiForge, AgentDB ni una capa RAG persistida como fuente en
esta ejecucion. Si quieres que este analisis pase a memoria de conocimiento,
la capa correcta seria ingerir despues este Markdown, el JSON, los PDFs y el
export JSON en WikiForge/AgentDB, dejando trazabilidad por fuente. En esta
entrega no afirmo que se haya hecho.

Computer Use si se uso para abrir Visual Paradigm y confirmar que el proyecto
muestra los dos Class Diagrams. La interfaz Java de VP solo expuso por
accesibilidad la galeria de diagramas, no cada clase o asociacion del lienzo;
por tanto, las propiedades finas se toman del `.vpp`/JSON exportado y no de
un supuesto clic individual en cada dialogo.

## Diagrama BD

El enunciado describe una organizacion que gestiona bases de datos
bibliograficas, universidades que contratan esas bases de datos, miembros de
universidad que consultan referencias, tablas personales de referencias y
facturacion mensual. En el canon de la profesora, eso se traduce a un Class
Diagram de base de datos con clases persistentes, claves y asociaciones
simples.

La BD resuelta contiene 8 clases:

| Clase | PK | FK | Atributos de negocio | Justificacion |
|---|---|---|---|---|
| `BD_Biblio` | `id_bd` | - | `nom_bd`, `precio`, `tema` | Es la base de datos bibliografica contratada por universidades. |
| `Universidad` | `id_uni` | - | `nom_uni`, `cod_uni`, `responsable` | Es el cliente institucional. |
| `Miembro_Uni` | `NIF_mbro` | `id_uni` | `nom_bro`, `clave_mbro`, `user`, `email` | Cada miembro pertenece a una universidad y recibe credenciales. |
| `Contrato` | `id_contrato` | `id_uni`, `id_bd` | `fecha_ini`, `fecha_fin` | Une universidad y base contratada durante un intervalo. |
| `Factura` | `num_fact` | - | `fecha_fact`, `importe` | Documento de cobro mensual. |
| `Referencia_biblio` | `id_ref` | `id_bd` | `título_ref`, `autor_ref`, `tipo_ref`, `resumen` | Referencias incluidas en una base bibliografica. |
| `EntradaTabla_ref` | `id_ref`, `NIF_mbro` | `id_ref`, `NIF_mbro` | - | Asociativa entre miembro y referencia guardada en su tabla. |
| `Linea_factura` | `num_fact`, `id_contrato` | `num_fact`, `id_contrato` | - | Asociativa entre factura y contratos facturados. |

Reglas visuales que conviene copiar:

- Las clases de BD usan fondo azul `rgb(122, 207, 245)`.
- Las PK aparecen con fondo blanco.
- Las FK aparecen en rojo.
- Si un atributo es PK y FK a la vez, combina ambas convenciones.
- Las operaciones estan ocultas.
- Las asociaciones de BD son simples: sin `Shared`, sin `Composited`, sin
  estereotipos.
- La multiplicidad se muestra de forma unilateral: el extremo origen queda
  `Unspecified` y el extremo destino lleva `0..*` o `1..*`.

Las 8 asociaciones son:

| Asociacion | Lectura | Multiplicidad visible canon |
|---|---|---|
| `Universidad -> Contrato` | Una universidad tiene contratos. | destino `1..*` |
| `BD_Biblio -> Contrato` | Una base puede estar en contratos. | destino `0..*` |
| `BD_Biblio -> Referencia_biblio` | Una base contiene referencias. | destino `1..*` |
| `Universidad -> Miembro_Uni` | Una universidad tiene miembros. | destino `0..*` |
| `Factura -> Linea_factura` | Una factura contiene lineas. | destino `1..*` |
| `Contrato -> Linea_factura` | Un contrato puede aparecer en lineas facturadas. | destino `1..*` |
| `Referencia_biblio -> EntradaTabla_ref` | Una referencia puede aparecer en tablas de miembros. | destino `0..*` |
| `Miembro_Uni -> EntradaTabla_ref` | Un miembro puede guardar referencias en su tabla. | destino `0..*` |

La nota relacional al pie es parte del estilo de entrega. Resume la estructura
de tablas con `@` para claves principales y deja explicitas las tablas
asociativas:

```text
BD_biblio=@id_bd+nom_bd+tema+precio
Referencia=@id_ref+cod_bd+autor+tipo_ref
Universidad=@id_uni+nom_uni+responsable+cod_uni
Miembro=@NIF_mbro+id_uni+nom_mbro+clave_mbro+user+email
EntradaTablaRef=@NIF_mbro+@cod_ref
Contrato=@id_contrato+id_bd+id_uni+fecha_ini+fecha_fin
Factura=@num_fact+fecha_fact+importe
Linea_fact=@num_fact+@id_contrato
```

## Vista Logica

El segundo diagrama modela un unico proceso: `Gestion Tabla Ref Mbro`. No es
otra BD; es una vista logica Web siguiendo el patron WAE/Conallen que se ve en
`Tema3_ModeladoWeb_AFG.pdf` y `Resumen_Modelado_WEB_final.pdf`.

La idea del proceso es:

1. El miembro entra por un menu.
2. Puede autenticarse como miembro existente o registrarse como nuevo miembro.
3. Si las credenciales fallan, vuelve o muestra mensaje.
4. Si se valida, se consulta su tabla de referencias.
5. Desde el menu de opciones puede dar de baja una referencia o buscar bases y
   referencias para anadirlas a su tabla.

Clases semanticas del diagrama: 31. El export JSON contiene 36 clases porque
Visual Paradigm materializa 5 artefactos internos asociados a link parameters.

### Estereotipos de clase

| Tipo | Significado en este ejercicio | Ejemplos |
|---|---|---|
| `<<página cte>>` | Pantalla HTML construida para el usuario. | `Menu Entrada Mbro`, `mostrar listado ref Tabla Mbro`, `mensaje mbro incorrecto` |
| `<<formulario HTML>>` | Formulario que captura datos. | `intro_user_clave_mbro`, `dat_mbro_nuevo`, `confirmar baja` |
| `<<página servidor>>` | Logica de servidor. | `validar mbro`, `registrar mbro`, `consultar bd Uni Mbro` |
| `<<link parameter>>` | Parametros que viajan en un enlace. | `mbro seleccionado`, `ref_baja`, `bd uni mbro` |
| Sin estereotipo | Fila o bloque de datos repetido dentro de una pagina. | `datos referencia Tabla Mbro`, `datos bd uni mbro` |

Hay una anomalia local relevante: `registrar ref alta tabla Ref Mbro` aparece
sin estereotipo en el export JSON, pero por posicion y flujo actua como pagina
servidor. La guia y el JSON la marcan como inferida, no como estereotipo
observado.

### Relaciones WAE

| Relacion | Uso |
|---|---|
| `<<link>>` | Navegacion desde una pagina cliente a otra pagina o a una pagina servidor. |
| `<<submit>>` | Envio de formulario a pagina servidor. |
| `<<build>>` | Pagina servidor construye una pagina cliente. |
| Agregacion `shared` | Pagina cliente contiene un formulario. Rombo blanco en la pagina. |
| Agregacion `composite` | Pagina de listado compone una fila de datos. Rombo negro en la pagina. |

Flujo principal reconstruido:

1. `Menu Entrada Mbro` enlaza a `mbro existente` y `mbro nuevo`.
2. `mbro existente` contiene el formulario `intro_user_clave_mbro`.
3. `intro_user_clave_mbro` envia `submit` a `validar mbro`.
4. `validar mbro` construye `mensaje mbro incorrecto` en caso de error.
5. `validar mbro` permite continuar a `Consultar Ref Tabal Mbro` con el link
   parameter `mbro seleccionado`.
6. `mbro nuevo` contiene `dat_mbro_nuevo`.
7. `dat_mbro_nuevo` envia `submit` a `registrar mbro`.
8. `registrar mbro` construye mensajes de error/exito: `mensaje mbro existe`,
   `mensaje_uni_incorrecta` y `mostrar user clave mbro`.
9. `Consultar Ref Tabal Mbro` construye `mostrar listado ref Tabla Mbro`.
10. `mostrar listado ref Tabla Mbro` compone `datos referencia Tabla Mbro` y
    enlaza al `Menu Opc Tabla Mbros`.
11. Desde `Menu Opc Tabla Mbros` se puede ir a baja con `ref_baja` o a busqueda
    de bases con `uni mbro`.
12. La rama de alta consulta bases, lista bases, consulta referencias de una
    base y finalmente registra la referencia elegida en la tabla del miembro.

Link parameters detectados:

| Link parameter | Atributos | Para que sirve |
|---|---|---|
| `mbro seleccionado` | `NIF_mbro`, `id_uni` | Llevar el miembro validado a la consulta de su tabla. |
| `ref_baja` | `id_ref`, `NIF_mbro` | Seleccionar la referencia que se quiere eliminar de la tabla. |
| `uni mbro` | `id_uni`, `NIF_mbro` | Buscar bases contratadas por la universidad del miembro. |
| `bd uni mbro` | `id_bd`, `NIF_mbro` | Consultar referencias de una base concreta para el miembro. |
| `ref_alta Tabla` | `id_ref`, `NIF_mbro` | Registrar una referencia elegida en la tabla del miembro. |

## Flujo manual en Visual Paradigm

Si un alumno tuviera que comprobarlo a mano en VP, el orden util seria este:

1. Abrir el `.vpp` y entrar en `Class Diagram (2)`.
2. Abrir primero `BD gest BDBiblio`.
3. Hacer clic en cada clase y revisar el nombre, atributos, operaciones
   ocultas, estereotipos vacios y colores.
4. Hacer doble clic en un atributo PK/FK o abrir propiedades para comprobar
   color de fondo/texto: PK blanco, FK rojo.
5. En una asociacion, hacer clic en el centro de la linea para ver la
   asociacion completa.
6. Hacer clic cerca de cada extremo para comprobar multiplicidad, rol,
   navegabilidad, aggregation kind y posibles qualifiers.
7. Repetir en la vista logica: primero clases por estereotipo, despues
   asociaciones por tipo.
8. En asociaciones con `link parameter`, revisar el centro de la asociacion y
   la clase de asociacion; no basta con pulsar cerca de un extremo.
9. En formularios, comprobar que la pagina cliente tiene agregacion `shared`
   hacia el formulario.
10. En listados, comprobar composicion `composite` desde la pagina de listado
    hacia la clase de datos.

La diferencia importante es que clicar el centro de una asociacion muestra la
relacion como elemento completo, mientras que clicar un extremo muestra
propiedades del extremo: multiplicidad, rol, navegabilidad y agregacion.

## Metodo para ejercicios nuevos

Para resolver un enunciado nuevo con este mismo formato:

1. Lee el enunciado por parrafos y aplica Abbott:
   - sustantivos persistentes -> candidatas a clases BD;
   - verbos de interaccion -> paginas servidor o transiciones;
   - datos introducidos por el usuario -> formularios;
   - listados/detalles -> paginas cliente y clases de datos;
   - identificadores pasados por enlaces -> link parameters.
2. Separa estrictamente BD y vista logica. No metas pantallas en la BD ni
   entidades persistentes como paginas WAE.
3. En BD, crea solo clases persistentes, marca PK/FK, y usa asociaciones
   simples con multiplicidad unilateral.
4. Si una relacion N:M necesita atributos o tabla propia, crea clase
   asociativa persistente como `Linea_factura` o `EntradaTabla_ref`.
5. Escribe la nota de tablas al pie con `@PK` y FKs visibles.
6. Elige un solo proceso para la vista logica, normalmente el proceso que el
   enunciado pide al final.
7. Dibuja la vista logica con el patron:
   pagina cliente -> formulario -> submit -> pagina servidor -> build -> pagina cliente.
8. Para cada listado, separa cabecera de pagina y fila repetida.
9. Para cada seleccion por enlace, crea `<<link parameter>>` con los ids que
   viajan.
10. Valida conteos y reglas 1:1: cada formulario agregado a su pagina, cada
    listado compuesto con su datos, cada servidor con al menos una salida
    `build` o transicion equivalente.

## Checklist de correccion

- BD tiene 8 clases persistentes.
- BD tiene 8 asociaciones simples.
- BD no usa agregaciones ni estereotipos.
- BD muestra PK/FK con el codigo visual de la profesora.
- Vista logica tiene 31 clases semanticas.
- Vista logica tiene 5 link parameters.
- Vista logica tiene 27 relaciones.
- Los formularios tienen agregacion `shared`.
- Los datos repetidos de listados tienen composicion `composite`.
- Las relaciones con parametros se revisan como link con association class,
  aunque el export JSON no siempre preserve el estereotipo `link`.

## Futuro WikiForge/RAG

Si se quiere convertir esto en memoria consultable, lo correcto seria crear una
entrada en WikiForge/AgentDB con:

- este documento como explicacion metodologica;
- `specs/bdbol-afg-spec.json` como verdad estructurada;
- hashes o rutas de los PDFs/PNGs/JSON de origen;
- decisiones de baja confianza como nodos separados;
- consultas tipo "como resolver una vista logica Conallen AFG" y "como
  distinguir clase BD de pagina WAE".

Eso queda fuera de esta entrega para no mezclar analisis local con memoria
persistente no solicitada de forma explicita.
