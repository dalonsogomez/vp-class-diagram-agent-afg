# 99 · Evidencia UI Computer Use — Visual Paradigm 2026-05-22

> Objetivo: dejar constancia verificable del estado real observado con
> Computer Use/CUA antes de ejecutar el recorrido clic-a-clic del guion 98.

## 1. Resultado observado

Visual Paradigm estaba ejecutándose y tenía cargado el proyecto correcto, pero
la ventana principal no estaba disponible para clics en el espacio visible de
macOS.

| Comprobación | Evidencia | Lectura |
|---|---|---|
| App en ejecución | `mcp__cua_driver__list_apps` mostró `JavaApplicationStub`, bundle `com.install4j.1106-5897-7327-6550.5` | Visual Paradigm nativo estaba abierto. |
| Proyecto cargado | `mcp__cua_driver__list_windows(pid=19183)` mostró ventana `Gestion_BDBIblio - Visual Paradigm Professional` | El `.vpp` correcto estaba cargado. |
| Visibilidad | La ventana principal tenía bounds `{x:1511,y:954,width:1482,height:881}` con `is_on_screen=false` | La ventana estaba fuera del área visible o en otro Space/display. |
| Estado del display | `system_profiler SPDisplaysDataType` mostró `Main Display: Yes`, `Online: Yes` y `Display Asleep: Yes` | El display principal existía, pero estaba dormido para captura/visibilidad práctica. |
| AX/screenshot | `get_window_state` devolvió solo menú/barra AX; `capture_mode=vision` no produjo screenshot | El canvas no estaba capturable en ese estado. |
| Computer Use oficial | `mcp__computer_use__get_app_state({app:"Visual Paradigm"})` devolvió `cgWindowNotFound` | Computer Use no podía operar la ventana. |
| Reapertura | `open -a "Visual Paradigm" "Gestion_BDBIblio (todos los diagramas).vpp"` no cambió la visibilidad | Abrir el fichero no bastó para traer la ventana al Space actual. |
| Reposicionamiento AX | AppleScript intentó activar y mover ventanas, pero System Events no veía ventanas AX del proceso | El problema era de ventana/Space/compositor, no de contenido del proyecto. |
| Menú `Show All` | Se ejecutó `AXPress` sobre `Show All`; la ventana siguió en `is_on_screen=false` | La recuperación automática no bastó para hacer visible el lienzo Java. |
| Foco/pantalla completa | `tell application "Visual Paradigm" to activate` y `Ctrl+Cmd+F` no cambiaron los bounds | VP aceptaba acciones de app, pero no recuperaba la ventana del proyecto. |
| Arrastre de barra de título | CUA publicó un drag local `(740,18) -> (120,18)`; los bounds siguieron en `{x:1511,y:954,...}` | El título/lienzo Java no respondió como una ventana normal arrastrable desde ese estado. |
| Instancia sobre copia temporal | `open -n -a "/Applications/Visual Paradigm.app" "/tmp/vp-afg-computer-use/Gestion_BDBIblio-computer-use-copy.vpp"` abrió `Workspace Launcher` visible en `pid=55995` | La copia temporal evitó tocar el `.vpp` original y confirmó que VP podía abrir una ventana nueva. |
| Sesión bloqueada | Una captura completa posterior mostró la pantalla de bloqueo de macOS: `Usa Touch ID o introduce la contraseña` | Aunque WindowServer liste ventanas, el usuario debe desbloquear la sesión antes de que Computer Use pueda hacer clics reales sobre VP. |

Conclusión: la evidencia UI actual prueba que el proyecto está cargado, pero no
prueba que se pueda clicar cada clase y asociación en esta sesión. Para iniciar
el guion 98, primero hay que recuperar una ventana visible y capturable.

## 2. Gate antes de ejecutar el guion 98

No empezar el recorrido clic-a-clic hasta que estas cuatro comprobaciones pasen:

```text
0. La sesión macOS está desbloqueada; la captura completa no muestra Touch ID/contraseña.
1. `list_windows(pid=<VP>)` muestra `is_on_screen=true` para la ventana del proyecto.
2. `get_app_state({app:"Visual Paradigm"})` no devuelve `cgWindowNotFound`.
3. Una captura de ventana muestra el diagrama abierto, no solo la barra de menú.
```

Si cualquiera falla, el cursor no tiene un objetivo fiable. En ese caso hay que
detener la parte visual y usar JSON/spec para propiedades finas.

## 3. Recuperación recomendada

1. Despertar y desbloquear físicamente el display principal; no basta con `caffeinate -u` si macOS está en pantalla de bloqueo.
2. Activar Visual Paradigm desde Dock o `Cmd+Tab`.
3. Usar Mission Control para localizar si la ventana está en otro escritorio.
4. Si aparece en un display virtual/desconectado, moverla manualmente al display principal.
5. Si la ventana no aparece, cerrar Visual Paradigm sin guardar si pregunta por cambios, y abrir el proyecto desde `Project -> Open`.
6. Repetir el gate anterior antes de clicar clases o asociaciones.

No se recomienda insistir con clics a ciegas cuando `cgWindowNotFound` sigue
apareciendo: se confundiría una limitación de macOS/Java con propiedades UML.
Si tras despertar/desbloquear pantalla, activar VP, `Show All`, `Ctrl+Cmd+F`
y arrastre de barra de título los bounds siguen fuera de pantalla, la
recuperación debe hacerla el usuario desde Mission Control/Dock o cerrando y
reabriendo VP sin guardar cambios.

## 4. Impacto en el objetivo docente

Esta evidencia no sustituye el análisis del proyecto. Sirve para enseñar al
alumno una regla metodológica importante: la UI se usa para ubicar y demostrar
el recorrido, pero la justificación UML debe mantenerse trazable al enunciado,
al export de Visual Paradigm y a `specs/bdbol-afg-spec.json`.

Cuando el gate sea verde, ejecutar:

```text
96-guia-alumno-computer-use-vp-afg.md -> preparación
97-mapa-clics-computer-use.md -> orden y puntos de cursor
98-guion-sesion-computer-use.md -> narración clase por clase y relación por relación
```

## 5. Actualización tras desbloqueo de sesión

La sesión macOS quedó desbloqueada y la ventana nativa correcta volvió a ser
capturable:

| Comprobación | Evidencia | Lectura |
|---|---|---|
| Ventana operativa | pid 19183, window_id 13403, título Gestion_BDBIblio - Visual Paradigm Professional | Se retomó la instancia nativa macOS, no la instancia temporal pid 55995. |
| Estado visual | list_windows(pid=19183) mantuvo is_on_screen=true para window_id 13403 | El lienzo Java era visible y clicable. |
| Apertura BD | Computer Use hizo doble clic sobre la miniatura de BD gest BDBiblio | Computer Use pudo accionar VP desde la galería. |
| Recorrido BD | Se seleccionaron visualmente las 8 clases y las 8 relaciones del diagrama BD | El orden siguió visual-paradigm-click-map-afg.json y click-map-bd-gest-bdbiblio.svg. |
| Apertura Vista Lógica | La ventana cambió a vista LÓGICO Gestión TablaREfMbro | Se pudo continuar sobre el segundo Class Diagram objetivo. |
| Recorrido Vista Lógica | Se seleccionaron elementos visibles del viewport actual, incluyendo páginas, formularios, link parameters y relaciones WAE | La vista completa requiere desplazamiento, pero los conteos canónicos quedan verificados por export/spec. |
| Integridad .vpp | stat mantuvo 2026-05-01 17:41:46 para Gestion_BDBIblio (ref-profesora).vpp y Gestion_BDBIblio (todos los diagramas).vpp | No se guardaron cambios sobre los originales durante esta inspección. |

## 6. Prioridad docente: clic derecho y propiedades

La parte más importante para enseñar al alumno no es solo señalar cajas, sino
abrir el menú contextual de cada clase o asociación y revisar qué propiedad
explica la decisión UML.

### 6.1 Ruta UI que debe seguir el alumno

| Elemento | Acción UI en Visual Paradigm | Qué comprobar | Por qué importa |
|---|---|---|---|
| Clase BD | Clic derecho sobre la clase -> Open Specification... o Stereotypes | Nombre, atributos visibles, ausencia de estereotipo, operaciones ocultas en entregable | La BD modela entidades persistentes, no pantallas ni acciones web. |
| Atributo PK/FK | Clic sobre el atributo o revisar especificación de la clase | PK con fondo blanco; FK en rojo; en asociativas, ambos atributos actúan como clave | Reproduce el formato AFG y traduce la nota relacional al diagrama. |
| Asociación BD | Clic derecho sobre la línea -> Role A (...) / Role B (...) | Multiplicity, Navigable, Aggregation Kind, nombre de rol | Demuestra que la BD usa asociaciones simples, sin estereotipo ni agregación. |
| Clase Vista Lógica | Clic derecho sobre la clase -> Open Specification... / Stereotypes | página cte, página servidor, formulario HTML o link parameter | Cada clase representa una pieza WAE del flujo, no una entidad persistente. |
| Relación Vista Lógica | Clic derecho sobre la línea -> Stereotypes y roles | link, submit, build, o agregación/composición sin estereotipo | Justifica navegación, envío de formulario, construcción de página o contención. |
| Link parameter | Clic derecho sobre la AssociationClass / clase link parameter | Atributos transportados (id_ref, NIF_mbro, id_uni, etc.) y relación a la que se une | Explica qué datos viajan en enlaces de selección. |

Las capturas aportadas por el usuario (Captura de pantalla 2026-05-22 a las
21.59.46.heic y Captura de pantalla 2026-05-22 a las 22.00.55.heic) confirman
visualmente la ruta de menú correcta: sobre una asociación aparece Role A,
Role B, Navigable, Multiplicity, Visibility y Aggregation Kind; en Vista Lógica
se observa el submenú de Navigable con Unspecified, True y False.

### 6.2 Limitación de esta ejecución automatizada

Computer Use/CUA pudo seleccionar elementos y mostrar el cursor sobre el lienzo,
pero la apertura del menú contextual no fue fiable desde acciones sintéticas:

| Intento | Resultado |
|---|---|
| mcp__cua_driver__right_click sobre clases/asociaciones | Seleccionó elementos o no produjo menú persistente. |
| mcp__computer_use__click con mouse_button=right y coordenadas reescaladas | No dejó visible el menú contextual en la captura posterior. |
| Shift+F10 tras seleccionar una relación | VP no abrió menú contextual. |
| Pestaña lateral Property | Permaneció como paleta de modelado; no expuso las propiedades finas del elemento seleccionado. |
| Clic derecho sobre clase visible dat_mbro_nuevo | No abrió menú contextual, pero sí seleccionó la clase y activó Model Explorer mostrando sus atributos clave_uni, email_mbro, NIF_mbro y nom_mbro. |

Por tanto, en esta evidencia se separa:

- UI observado: diagrama abierto, elementos seleccionados, estilo visual y ruta
  de menú contextual confirmada por capturas; para clases, Model Explorer sí
  mostró atributos al seleccionar dat_mbro_nuevo.
- Export/spec verificado: multiplicidad, navegabilidad, agregación,
  estereotipos y conteos.
- No verificado por UI automatizada: apertura repetida del menú contextual para
  todos los elementos mediante el cursor sintético.

## 7. Propiedades verificadas para explicar clic-a-clic

### 7.1 BD gest BDBiblio

| Conteo | Valor |
|---|---|
| Clases | 8 |
| Asociaciones | 8 |
| Link parameters | 0 |

| Clase | Tipo | Atributos clave observables | Decisión razonada |
|---|---|---|---|
| Linea_factura | asociativa | num_fact, id_contrato | Une factura y contrato facturado; sus atributos son referencias clave. |
| Factura | persistente | num_fact, fecha_fact, importe | Documento mensual de cobro. |
| BD_Biblio | persistente | id_bd, nom_bd, precio, tema | Base bibliográfica contratada y fuente de referencias. |
| Universidad | persistente | id_uni, nom_uni, cod_uni, responsable | Cliente institucional del sistema. |
| Contrato | persistente/asociativa del dominio | id_contrato, id_uni, id_bd, fecha_ini, fecha_fin | Materializa la contratación entre universidad y base, con fechas. |
| Referencia_biblio | persistente | id_ref, id_bd, título_ref, autor_ref, tipo_ref, resumen | Unidad bibliográfica contenida en una BD. |
| Miembro_Uni | persistente | NIF_mbro, id_uni, nom_bro, clave_mbro, user, email | Usuario que pertenece a una universidad. |
| EntradaTabla_ref | asociativa | id_ref, NIF_mbro | Guarda referencias en la tabla personal del miembro. |

| Relación | Multiplicidad comprobada | Navegabilidad | Agregación | Traducción razonada |
|---|---|---|---|---|
| Universidad -> Contrato | origen Unspecified, destino 1..* | 0 / 0 | none / none | Una universidad puede tener contratos; cada contrato pertenece a una universidad. |
| BD_Biblio -> Contrato | origen Unspecified, destino 0..* | 0 / 0 | none / none | Una BD puede no estar contratada o aparecer en varios contratos. |
| BD_Biblio -> Referencia_biblio | origen Unspecified, destino 1..* | 0 / 0 | none / none | Una BD contiene una o más referencias. |
| Universidad -> Miembro_Uni | origen Unspecified, destino 0..* | 0 / 0 | none / none | Una universidad puede tener cero o más miembros. |
| Factura -> Linea_factura | origen Unspecified, destino 1..* | 0 / 0 | none / none | Una factura tiene una o más líneas. |
| Contrato -> Linea_factura | origen Unspecified, destino 1..* | 0 / 0 | none / none | Una línea factura un contrato concreto. |
| Referencia_biblio -> EntradaTabla_ref | origen Unspecified, destino 0..* | 0 / 0 | none / none | Una referencia puede guardarse en varias tablas personales. |
| Miembro_Uni -> EntradaTabla_ref | origen Unspecified, destino 0..* | 0 / 0 | none / none | Un miembro guarda cero o más referencias. |

La regla AFG confirmada es que las asociaciones BD son simples: sin
estereotipo, sin agregación, con multiplicidad puesta solo en el extremo destino
relevante y con las claves traducidas en la nota relacional usando @.

### 7.2 Vista Lógica Gestión TablaREfMbro

| Conteo | Valor |
|---|---|
| Clases semánticas | 31 |
| Relaciones | 27 |
| Link parameters | 5 |

| Grupo | Elementos principales | Regla que explica su presencia |
|---|---|---|
| Entrada/autenticación | Menu Entrada Mbro, mbro existente, intro_user_clave_mbro, validar mbro, mensaje mbro incorrecto | La página cliente ofrece opción de acceso; el formulario hace submit; el servidor valida y construye resultado o error. |
| Alta de miembro | mbro nuevo, dat_mbro_nuevo, registrar mbro, mensaje mbro existe, mostrar user clave mbro, mensaje_uni_incorrecta | El alta usa formulario HTML y página servidor; las salidas son páginas cliente construidas por el servidor. |
| Consulta tabla miembro | Consultar Ref Tabal Mbro, mostrar listado ref Tabla Mbro, datos referencia Tabla Mbro, Menu Opc Tabla Mbros | La página servidor consulta; el listado cliente compone filas de datos; el menú enlaza a operaciones. |
| Baja de referencia | ref_baja, Consultar Ref Baja, mostrar ref baja Tabla, confirmar baja, eliminarRef Tabla | La selección viaja como link parameter; confirmación es formulario; eliminación es acción servidor. |
| Alta desde BD universidad | uni mbro, consultar bd Uni Mbro, mostrar listado bd uni mbro, bd uni mbro, consultar ref bd uni mbro, mostrar listado ref bd uni mbro, ref_alta Tabla, registrar ref alta tabla Ref Mbro | Cada selección de base/referencia necesita parámetros; los listados se modelan como páginas cliente con filas compuestas. |

| Tipo de relación | Propiedad verificada | Uso en el diagrama |
|---|---|---|
| link | estereotipo link, navegabilidad de origen a destino | Navegación entre páginas cliente o hacia servidor cuando se selecciona una opción. |
| submit | estereotipo submit | Envío de formulario HTML a página servidor. |
| build | estereotipo build | Página servidor construye una página cliente de respuesta. |
| Shared aggregation | aggregation=shared en el extremo contenedor | Página cliente contiene formulario HTML. |
| Composite aggregation | aggregation=composite en el extremo contenedor | Página de listado contiene filas repetidas de datos. |
| AssociationClass link parameter | clase semántica con atributos y relación adjunta | Transporta identificadores en enlaces de selección. |

Los 5 link parameter verificados son:

| Link parameter | Asociación a la que se adjunta | Atributos transportados |
|---|---|---|
| mbro seleccionado | validar mbro -> Consultar Ref Tabal Mbro | NIF_mbro, id_uni |
| uni mbro | Menu Opc Tabla Mbros -> consultar bd Uni Mbro | id_uni, NIF_mbro |
| ref_baja | Menu Opc Tabla Mbros -> Consultar Ref Baja | id_ref, NIF_mbro |
| bd uni mbro | mostrar listado bd uni mbro -> consultar ref bd uni mbro | id_bd, NIF_mbro |
| ref_alta Tabla | mostrar listado ref  bd uni mbro -> registrar ref alta tabla Ref Mbro | id_ref, NIF_mbro |

## 8. Receta reusable para el alumno

1. Leer el enunciado y separar sustantivos persistentes de pantallas/acciones.
2. Dibujar la BD solo con entidades persistentes y asociativas; nada de páginas.
3. Para cada asociación BD, hacer clic derecho y revisar Role A/Role B:
   multiplicidad, navegabilidad y agregación. En estilo AFG debe quedar como
   asociación simple sin estereotipo ni agregación.
4. Añadir estilo BD: clase azul #7acff5, PK con fondo blanco, FK en rojo,
   operaciones ocultas y nota relacional con @.
5. Elegir un único proceso para Vista Lógica, normalmente el apartado más
   procedimental del enunciado.
6. Convertir cada paso del flujo en WAE: página cliente, formulario HTML,
   página servidor, mensaje, listado o link parameter.
7. Para cada relación WAE, hacer clic derecho y justificar: link si navega,
   submit si envía formulario, build si el servidor construye una página,
   shared aggregation si una página contiene formulario, composite aggregation
   si una página contiene filas repetidas.
8. Verificar conteos y propiedades contra specs/bdbol-afg-spec.json y el
   export JSON antes de exportar el PDF final.
