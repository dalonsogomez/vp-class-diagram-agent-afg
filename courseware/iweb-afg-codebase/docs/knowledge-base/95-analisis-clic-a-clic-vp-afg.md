# 95 · Análisis clic-a-clic VP AFG — BDBOL / Gestion_BDBiblio

> Objetivo: explicar con evidencia cómo está construido el proyecto de la
> profesora en Visual Paradigm y convertirlo en un método reusable para resolver
> nuevos enunciados IWeb / WAE / Conallen con el mismo estilo AFG.

## 1. Alcance y fuentes

Este análisis cubre solo los dos Class Diagrams relevantes para el estilo de
entrega AFG:

| Diagrama | Propósito | Fuente visual |
|---|---|---|
| `BD gest BDBiblio` | Clases persistentes que forman la BD del sistema | `BD gest BDBiblio.pdf`, `BD gest BDBiblio.png` |
| `vista LÓGICO Gestión TablaREfMbro` | Vista lógica WAE de un proceso concreto | `vista LÓGICO Gestión TablaREfMbro.pdf`, `vista LÓGICO Gestión TablaREfMbro.png` |

Fuentes usadas:

| Tipo de fuente | Archivo / herramienta | Uso |
|---|---|---|
| Enunciado | `bd_bibloograficas_IWEB.pdf` | Justificar entidades, asociaciones y proceso elegido |
| Proyecto VP | `Gestion_BDBIblio (todos los diagramas).vpp` | Fuente estructural del modelo Visual Paradigm |
| Export estructurado | `visual-paradigm-all-class-diagrams-export.json` | Colores, atributos, estereotipos, relaciones y extremos |
| Análisis MCP VP | `<user-home>/Developer/ai/uml-class_diagram/.vp-class-diagram-agent/vpp_analyses/vpp_1c20f5e5b8d3.json` | Verificación fresca de diagramas, clases, atributos y relaciones del `.vpp` |
| Spec sintetizada | `specs/bdbol-afg-spec.json` | Conteos, matrices normalizadas y racionales |
| Renders | PDFs/PNGs de BD y Vista Lógica | Validación visual de lo que ve el alumno/profesora |
| Teoría | `Resumen_Modelado_WEB_final.pdf`, `Tema2_IWeb.pdf`, `Tema3_ModeladoWeb_AFG.pdf` | Marco WAE / Conallen / modelado IWeb |
| UI real | Computer Use + CUA Driver sobre `/Applications/Visual Paradigm.app` | Verificar límites reales del clic en VP macOS |

No se ha modificado ningún `.vpp` original. Este documento añade una capa de
evidencia y método sobre los artefactos existentes.

## 2. Resultado de la inspección UI real

La inspección UI se hizo con Visual Paradigm nativo macOS:

- App detectada: `/Applications/Visual Paradigm.app`.
- Bundle: `com.install4j.1106-5897-7327-6550.5`.
- Computer Use pudo leer la ventana principal y el árbol de accesibilidad.
- La primera sesión restaurada por VP estaba en `servigrua_enunciado1_bd_vl.vpp`.
- Tras abrir el proyecto BDBOL, la ventana activa quedó como
  `Gestion_BDBIblio - Visual Paradigm Professional`.
- La galería de diagramas mostró exactamente `Class Diagram (2)` con
  `BD gest BDBiblio` y `vista LÓGICO Gestión TablaREfMbro`.
- La ruta visible en Computer Use fue
  `<user-home>/Developer/visual_paradigm/VPFiles/Gestion_BDBIblio (ref-profesora).vpp`;
  el contraste estructural se hizo además contra
  `Gestion_BDBIblio (todos los diagramas).vpp` en este repo.
- Se intentó abrir el diagrama desde la galería con doble clic, `Return` y
  `Cmd+Shift+D`; VP confirmó la acción `Jump to Diagram`, pero el canvas Java
  no expuso los elementos de clase/asociación como nodos AX auditables.

Conclusión operativa:

1. La UI sirve para validar el flujo de clics: seleccionar clase, seleccionar
   atributo, seleccionar centro/extremos de asociación y abrir
   `Open Specification`.
2. En este Mac, el lienzo Java de VP no expone de forma fiable cada clase y cada
   asociación como nodos AX clicables. Esto ya está documentado en
   `80-troubleshooting-vp-mac.md`.
3. Por rigor, las propiedades finas de todos los elementos se marcan como
   verificadas por `.vpp`/JSON/export/análisis MCP cuando no fueron observables
   por clic en la ventana correcta.

### 2.1 Protocolo clic-a-clic que se debe seguir en VP

Para auditar manualmente el proyecto BDBOL cuando esté abierto:

1. Abrir `Gestion_BDBIblio (todos los diagramas).vpp` desde
   `Project -> Open` dentro de Visual Paradigm.
2. Cambiar a `BD gest BDBiblio`.
3. Clicar una clase. Deben aparecer handles negros alrededor del rectángulo.
4. Abrir `Open Specification` de la clase para comprobar nombre,
   estereotipos, atributos, operaciones y presentación.
5. Clicar un atributo PK/FK y abrir su especificación o propiedades: PK debe
   tener fondo blanco; FK debe tener texto rojo.
6. Clicar el centro de una asociación: se inspecciona el conector como modelo.
7. Clicar cerca de cada extremo de la asociación: se inspecciona multiplicidad,
   navegabilidad, rol y tipo de agregación de ese extremo.
8. Repetir en `vista LÓGICO Gestión TablaREfMbro`, primero clases por
   estereotipo y después relaciones por tipo.
9. En relaciones con `link parameter`, revisar tanto el conector `link` como
   la `AssociationClass` que cuelga visualmente de la línea.

## 3. Lectura razonada del enunciado

El enunciado define una organización que gestiona bases de datos bibliográficas,
universidades que contratan esas bases, miembros universitarios que acceden a
referencias, tablas personales de referencias y facturación mensual.

Fragmentos decisivos:

| Fragmento del enunciado | Decisión UML |
|---|---|
| "dispone de varias bases de datos, cada una de diferentes temas y con distintas tarifas" | Clase persistente `BD_Biblio` con `tema` y `precio` |
| "cada universidad contrata las bases de datos que le interesan" | Clase `Universidad`, entidad persistente `Contrato`, asociaciones Universidad-Contrato y BD_Biblio-Contrato |
| "cada universidad tiene sus propios miembros" | Clase `Miembro_Uni` con FK `id_uni` y asociación Universidad-Miembro_Uni |
| "cada miembro se le asigna un código y clave" | Atributos `user` y `clave_mbro` en `Miembro_Uni`; formulario de acceso en Vista Lógica |
| "crear su propia tabla de referencias" | Clase asociativa `EntradaTabla_ref` entre `Miembro_Uni` y `Referencia_biblio` |
| "consultar... referencias... disponibles en cada una de las bases de datos contratadas" | Flujo WAE de consulta de BD uni, listado de referencias y alta en tabla |
| "eliminar aquellas que considere que ya no le interese tener" | Rama WAE de baja: `Consultar Ref Baja`, `mostrar ref baja Tabla`, `confirmar baja`, `eliminarRef Tabla` |
| "mensualmente se factura a cada universidad por cada una de las bases de datos contratadas" | `Factura`, `Linea_factura` y relación con `Contrato` |
| "Diagrama de Secuencias detallado... para la gestión completa de la tabla de referencias" | La Vista Lógica modela un único proceso: `Gestión Tabla Ref Mbro` |

La profesora separa dos mundos:

- BD: sustantivos persistentes y relaciones de almacenamiento.
- Vista Lógica: pantallas, formularios, lógica servidor, listados y parámetros
  que viajan durante el proceso concreto.

## 4. Diagrama BD — matriz de clases

Reglas aplicadas:

- Solo clases persistentes.
- Sin estereotipos en clases BD.
- Sin agregaciones en asociaciones BD.
- Fill de todas las clases: `rgb(122, 207, 245)`.
- PK: fondo blanco `rgb(255, 255, 255)`.
- FK: texto rojo `rgb(255, 0, 0)`.
- Operaciones presentes en el modelo, pero ocultas en el PDF entregable.

| Clase | Tipo | Atributos y claves | Justificación |
|---|---|---|---|
| `BD_Biblio` | Entidad persistente | `@id_bd`, `nom_bd`, `precio`, `tema` | Base bibliográfica contratada y consultada |
| `Universidad` | Entidad persistente | `@id_uni`, `nom_uni`, `cod_uni`, `responsable` | Cliente institucional que contrata bases y agrupa miembros |
| `Miembro_Uni` | Entidad persistente | `@NIF_mbro`, `*id_uni`, `nom_bro`, `clave_mbro`, `user`, `email` | Usuario miembro de una universidad |
| `Contrato` | Entidad persistente | `@id_contrato`, `*id_uni`, `*id_bd`, `fecha_ini`, `fecha_fin` | Relación persistente entre universidad y base contratada |
| `Factura` | Entidad persistente | `@num_fact`, `fecha_fact`, `importe` | Facturación mensual a universidad |
| `Referencia_biblio` | Entidad persistente | `@id_ref`, `*id_bd`, `título_ref`, `autor_ref`, `tipo_ref`, `resumen` | Referencia contenida en una BD bibliográfica |
| `EntradaTabla_ref` | Asociativa persistente | `@*id_ref`, `@*NIF_mbro` | Entrada en la tabla personal de referencias de un miembro |
| `Linea_factura` | Asociativa persistente | `@*num_fact`, `@*id_contrato` | Detalle que vincula factura y contrato facturado |

Evidencia de color en el export:

- Todas las clases anteriores tienen `background/fill_color = [122,207,245,255]`.
- PK simples como `BD_Biblio.id_bd`, `Universidad.id_uni`,
  `Miembro_Uni.NIF_mbro`, `Factura.num_fact` aparecen con fondo blanco.
- FKs como `Contrato.id_uni`, `Contrato.id_bd`,
  `Referencia_biblio.id_bd`, `Miembro_Uni.id_uni` aparecen con foreground rojo.
- PK/FK compuestas como `EntradaTabla_ref.id_ref` y
  `Linea_factura.id_contrato` combinan fondo blanco y foreground rojo.

## 5. Diagrama BD — matriz de asociaciones

Todas las asociaciones BD son UML Association simples:

- `from_end.multiplicity = Unspecified`.
- `to_end.multiplicity = 0..*` o `1..*`.
- `aggregation_kind = none` en ambos extremos.
- `show_navigation_arrows = 0`.
- `stereotypes = []`.

| Origen | Destino | Multiplicidad destino | Razonamiento |
|---|---|---:|---|
| `Universidad` | `Contrato` | `1..*` | Una universidad puede tener contratos; cada contrato pertenece a una universidad |
| `BD_Biblio` | `Contrato` | `0..*` | Una base puede no estar contratada o estar en varios contratos |
| `BD_Biblio` | `Referencia_biblio` | `1..*` | Una base bibliográfica contiene una o más referencias |
| `Universidad` | `Miembro_Uni` | `0..*` | Una universidad puede tener cero o más miembros registrados |
| `Factura` | `Linea_factura` | `1..*` | Una factura tiene una o más líneas |
| `Contrato` | `Linea_factura` | `1..*` | Las líneas referencian contratos facturados |
| `Referencia_biblio` | `EntradaTabla_ref` | `0..*` | Una referencia puede aparecer en cero o más tablas personales |
| `Miembro_Uni` | `EntradaTabla_ref` | `0..*` | Un miembro puede guardar cero o más referencias |

### 5.1 Nota relacional BD

La nota al pie del diagrama no es SQL: es sintaxis AFG. Usa `@` para PK y
mantiene los atributos en formato compacto:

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

La nota refuerza la lectura de BD: no muestra pantallas ni flujos, solo tablas,
campos y claves.

## 6. Vista Lógica — propósito del diagrama

La Vista Lógica no representa toda la aplicación. Modela un único proceso:
`Gestión Tabla Ref Mbro`, porque el enunciado pide detalle para la gestión
completa de la tabla de referencias de cada miembro.

Patrón de la profesora:

1. Página cliente inicial.
2. Ramas de miembro existente y miembro nuevo.
3. Formularios embebidos con agregación shared.
4. Submit del formulario a página servidor.
5. Servidor construye página cliente de éxito/error/listado.
6. Listados componen clases de datos repetidos.
7. Links de selección llevan ids mediante `link parameter`.

## 7. Vista Lógica — matriz de clases

### 7.1 Páginas cliente `«página cte»`

| Clase | Atributos visibles | Función |
|---|---|---|
| `Menu Entrada Mbro` | — | Pantalla inicial: elegir miembro existente o nuevo |
| `mbro existente` | — | Contiene formulario de acceso |
| `mbro nuevo` | — | Contiene formulario de alta |
| `mensaje mbro incorrecto` | — | Error por credenciales inválidas |
| `mostrar user clave mbro` | `user`, `clave_mbro` | Muestra credenciales tras registro correcto |
| `mensaje mbro existe` | — | Error por miembro ya existente |
| `mostrar listado ref Tabla Mbro` | `nom_mbro` | Lista la tabla personal del miembro |
| `Menu Opc Tabla Mbros` | — | Menú de operaciones sobre la tabla |
| `mostrar ref baja Tabla` | `id_ref`, `título`, `autores` | Muestra referencia candidata a baja |
| `mostrar listado bd uni mbro` | `cod_uni` | Lista BDs contratadas por la universidad del miembro |
| `mostrar listado ref  bd uni mbro` | `cod_bd`, `nom_bd` | Lista referencias de una BD seleccionada |
| `mensaje_uni_incorrecta` | — | Error al registrar miembro con universidad incorrecta |

### 7.2 Páginas servidor `«página servidor»`

| Clase | Función |
|---|---|
| `validar mbro` | Valida credenciales de miembro existente |
| `Consultar Ref Tabal Mbro` | Consulta la tabla de referencias del miembro |
| `registrar mbro` | Registra un nuevo miembro |
| `Consultar Ref Baja` | Recupera referencia que se quiere eliminar |
| `eliminarRef Tabla` | Elimina una entrada de la tabla personal |
| `consultar bd Uni Mbro` | Consulta BDs contratadas por la universidad del miembro |
| `consultar ref bd uni mbro` | Consulta referencias de una BD de la universidad |
| `registrar ref alta tabla Ref Mbro` | Registra una referencia seleccionada en la tabla del miembro |

### 7.3 Formularios `«formulario HTML»`

| Formulario | Campos | Contenido por | Submit hacia |
|---|---|---|---|
| `intro_user_clave_mbro` | `user`, `clave` | `mbro existente` | `validar mbro` |
| `dat_mbro_nuevo` | `NIF_mbro`, `nom_mbro`, `email_mbro`, `clave_uni` | `mbro nuevo` | `registrar mbro` |
| `confirmar baja` | `respuesta_baja` | `mostrar ref baja Tabla` | `eliminarRef Tabla` |

Regla fija: la página cliente contiene el formulario con aggregation
`shared` en el lado de la página. El formulario no "navega" por sí solo hasta
que aparece el `submit`.

### 7.4 Clases de datos repetidos sin estereotipo

| Clase | Campos | Compuesta por |
|---|---|---|
| `datos referencia Tabla Mbro` | `id_ref`, `título`, `autores` | `mostrar listado ref Tabla Mbro` |
| `datos bd uni mbro` | `id_bd`, `nom_bd` | `mostrar listado bd uni mbro` |
| `dato ref bd uni mbro` | `id_ref`, `título`, `autores` | `mostrar listado ref  bd uni mbro` |

Regla fija: las filas repetidas de un listado son composición
`composite` desde la página de listado hacia la clase de datos.

### 7.5 Link parameters `«link parameter»`

| Link parameter | Atributos | Asociado a |
|---|---|---|
| `mbro seleccionado` | `NIF_mbro`, `id_uni` | `validar mbro -> Consultar Ref Tabal Mbro` |
| `ref_baja` | `id_ref`, `NIF_mbro` | `Menu Opc Tabla Mbros -> Consultar Ref Baja` |
| `uni mbro` | `id_uni`, `NIF_mbro` | `Menu Opc Tabla Mbros -> consultar bd Uni Mbro` |
| `bd uni mbro` | `id_bd`, `NIF_mbro` | `mostrar listado bd uni mbro -> consultar ref bd uni mbro` |
| `ref_alta Tabla` | `id_ref`, `NIF_mbro` | `mostrar listado ref  bd uni mbro -> registrar ref alta tabla Ref Mbro` |

Razonamiento: cada `link parameter` aparece cuando el usuario selecciona algo
por enlace y el servidor necesita ids que no se ven necesariamente como texto
principal de la pantalla.

## 8. Vista Lógica — matriz de relaciones

| Origen | Destino | Tipo | Razonamiento |
|---|---|---|---|
| `Menu Entrada Mbro` | `mbro existente` | `link` | Rama para usuario ya registrado |
| `Menu Entrada Mbro` | `mbro nuevo` | `link` | Rama para alta de nuevo miembro |
| `mbro existente` | `intro_user_clave_mbro` | `shared` | La página contiene el formulario de login |
| `mbro nuevo` | `dat_mbro_nuevo` | `shared` | La página contiene el formulario de alta |
| `intro_user_clave_mbro` | `validar mbro` | `submit` | Envío de credenciales |
| `validar mbro` | `mensaje mbro incorrecto` | `build` | Error si credenciales no validan |
| `validar mbro` | `Consultar Ref Tabal Mbro` | `link` + `mbro seleccionado` | Paso con ids del miembro validado |
| `validar mbro` | `Menu Entrada Mbro` | `link` | Vuelta al menú |
| `dat_mbro_nuevo` | `registrar mbro` | `submit` | Envío de datos de alta |
| `registrar mbro` | `mensaje mbro existe` | `build` | Error por miembro ya existente |
| `registrar mbro` | `mostrar user clave mbro` | `build` | Alta correcta: mostrar credenciales |
| `mostrar user clave mbro` | `intro_user_clave_mbro` | `link` | Tras alta, usuario puede identificarse |
| `Consultar Ref Tabal Mbro` | `mostrar listado ref Tabla Mbro` | `build` | Construye listado de tabla personal |
| `mostrar listado ref Tabla Mbro` | `datos referencia Tabla Mbro` | `composite` | El listado compone filas de referencia |
| `mostrar listado ref Tabla Mbro` | `Menu Opc Tabla Mbros` | `link` | Ir a opciones de gestión |
| `Menu Opc Tabla Mbros` | `Consultar Ref Baja` | `link` + `ref_baja` | Seleccionar referencia a eliminar |
| `Consultar Ref Baja` | `mostrar ref baja Tabla` | `build` | Construye pantalla de confirmación de baja |
| `mostrar ref baja Tabla` | `confirmar baja` | `shared` | La pantalla contiene formulario de confirmación |
| `confirmar baja` | `eliminarRef Tabla` | `submit` | Enviar confirmación de baja |
| `Menu Opc Tabla Mbros` | `consultar bd Uni Mbro` | `link` + `uni mbro` | Ir a BDs disponibles de la universidad |
| `consultar bd Uni Mbro` | `mostrar listado bd uni mbro` | `build` | Construye listado de bases contratadas |
| `mostrar listado bd uni mbro` | `datos bd uni mbro` | `composite` | El listado compone filas de BD |
| `mostrar listado bd uni mbro` | `consultar ref bd uni mbro` | `link` + `bd uni mbro` | Seleccionar BD para ver referencias |
| `consultar ref bd uni mbro` | `mostrar listado ref  bd uni mbro` | `build` | Construye listado de referencias de esa BD |
| `mostrar listado ref  bd uni mbro` | `dato ref bd uni mbro` | `composite` | El listado compone filas de referencia |
| `mostrar listado ref  bd uni mbro` | `registrar ref alta tabla Ref Mbro` | `link` + `ref_alta Tabla` | Seleccionar referencia para guardarla |
| `registrar mbro` | `mensaje_uni_incorrecta` | `build` | Error si el código de universidad no es correcto |

Nota importante: en el export algunas relaciones que semánticamente son
`link` se conservan como nombre de relación o como `AssociationClass`, no
siempre como estereotipo textual. Por eso se valida contra spec + PDF + forma
visual.

## 9. Cómo construir el BD paso a paso

1. Leer todo el enunciado y subrayar sustantivos persistentes.
2. Convertir en clases solo los conceptos que deben quedar almacenados:
   entidades principales y tablas asociativas con significado propio.
3. Para cada clase, elegir una PK mínima y estable.
4. Añadir FKs en la clase que referencia: no crear clases de pantalla ni
   acciones en el BD.
5. Resolver N:M con clases asociativas cuando el sistema necesita conservar la
   combinación o facturar/estadisticar sobre ella.
6. Dibujar clases con fill azul AFG.
7. Aplicar color a atributos: PK fondo blanco, FK texto rojo.
8. Crear asociaciones simples, sin estereotipos ni agregaciones.
9. Dejar la multiplicidad del extremo origen en `Unspecified` y poner solo la
   multiplicidad relevante en el destino.
10. Ocultar operaciones en la presentación antes de exportar el PDF.
11. Añadir la nota relacional al pie usando `@` para PK.
12. Exportar y comprobar que el PDF no muestra operaciones ni elementos WAE.

## 10. Cómo construir la Vista Lógica paso a paso

1. Identificar el único proceso pedido por el enunciado. En BDBOL es
   `Gestión Tabla Ref Mbro`.
2. Listar las pantallas que ve el usuario: menús, mensajes, listados y
   pantallas de confirmación.
3. Marcar cada pantalla con `«página cte»`.
4. Identificar formularios y sus campos. Cada formulario va como clase
   `«formulario HTML»`.
5. Unir página cliente y formulario con shared aggregation desde la página.
6. Identificar acciones de servidor: validar, registrar, consultar, eliminar.
   Cada una va como `«página servidor»`.
7. Conectar formulario a servidor con `«submit»`.
8. Conectar servidor a página cliente construida con `«build»`.
9. Para listados, crear una clase de datos sin estereotipo con los campos de una
   fila repetida.
10. Unir página de listado y fila de datos con composición `composite` desde
    el listado.
11. Donde el usuario selecciona un elemento por enlace, añadir `«link»` y una
    `AssociationClass` `«link parameter»` con los ids que viajan.
12. Revisar que la Vista Lógica no contiene clases persistentes de BD salvo como
    datos de pantalla/listado; el objetivo es el flujo web, no el esquema SQL.

## 11. Checklist reusable para nuevos enunciados

### BD

- [ ] El diagrama contiene solo clases persistentes.
- [ ] Cada clase tiene PK marcada visualmente.
- [ ] Cada FK aparece en la clase referenciante y en rojo.
- [ ] Las tablas asociativas tienen PK compuesta cuando corresponde.
- [ ] Las asociaciones BD no tienen estereotipos.
- [ ] Las asociaciones BD no tienen aggregation.
- [ ] La multiplicidad está puesta al estilo AFG: origen `Unspecified`,
  destino `0..*` o `1..*`.
- [ ] Las operaciones están ocultas en el PDF final.
- [ ] Hay nota relacional con `@` para PK.

### Vista Lógica

- [ ] Se modela un único proceso, no toda la aplicación.
- [ ] Cada pantalla visible es `«página cte»`.
- [ ] Cada acción servidor es `«página servidor»`.
- [ ] Cada formulario es `«formulario HTML»`.
- [ ] Página que contiene formulario usa shared aggregation desde la página.
- [ ] Formulario hacia servidor usa `«submit»`.
- [ ] Servidor hacia página construida usa `«build»`.
- [ ] Listado hacia fila de datos usa composite aggregation desde el listado.
- [ ] Cada selección por enlace que requiere ids usa `«link parameter»`.
- [ ] Los estereotipos están en español y minúscula, con tildes.

## 12. Validación realizada

Conteos canónicos:

| Métrica | Resultado |
|---|---:|
| Clases BD | 8 |
| Asociaciones BD | 8 |
| Páginas cliente VL | 12 |
| Páginas servidor VL | 8 |
| Formularios VL | 3 |
| Filas de datos VL | 3 |
| Link parameters VL | 5 |
| Relaciones VL | 27 |

Comandos de validación usados:

```bash
jq '[(.bd.classes|length), (.bd.associations|length)]' specs/bdbol-afg-spec.json
jq '[(.vl.pages_client|length), (.vl.pages_server|length), (.vl.forms|length), (.vl.data_rows|length), (.vl.link_params|length), (.vl.associations|length)]' specs/bdbol-afg-spec.json
jq -r '.diagrams[] | select(.name=="BD gest BDBiblio") | .semantic_classes[] | [.name, (.background|@json)] | @tsv' visual-paradigm-all-class-diagrams-export.json
jq -r '.diagrams[] | select(.name=="BD gest BDBiblio") | .relationships[] | [.from_end.type.name, .to_end.type.name, .from_end.multiplicity, .to_end.multiplicity, .from_end.aggregation_kind, .to_end.aggregation_kind] | @tsv' visual-paradigm-all-class-diagrams-export.json
```

Validación visual:

- `BD gest BDBiblio.pdf` muestra las 8 clases persistentes, multiplicidades
  unilaterales y nota relacional.
- `vista LÓGICO Gestión TablaREfMbro.pdf` muestra estereotipos WAE,
  formularios, link parameters, shared/composite aggregations y flujo del
  proceso.
- El texto extraído de los PDFs confirma que el render entregable no muestra
  las operaciones del BD, aunque el modelo `.vpp` sí conserva operaciones.

## 13. Limitaciones y cómo tratarlas

| Limitación | Tratamiento correcto |
|---|---|
| VP macOS puede mantener abierto otro proyecto y no cambiar al `.vpp` objetivo con `open -a` | No cerrar sesiones del usuario; usar `Project -> Open` manual o una copia aislada |
| El lienzo Java no expone todas las clases/asociaciones como elementos AX | Usar clic para verificar flujo y export `.vpp`/JSON para propiedades finas |
| AssociationClass puede aparecer en export como artifact sin nombre | Validar contra spec, PDF y posición visual del link parameter |
| El PDF puede truncar estereotipos largos | El modelo real conserva `link`, `submit`, `build`; el PDF puede abreviar visualmente |
| Las operaciones existen en modelo pero no en PDF BD | Considerar la presentación del PDF como criterio de entrega |

## 14. Base de conocimiento RAG en WikiForge/Fairlead

Este informe queda integrado en la KB del proyecto
`visual-paradigm-iweb-afg`, cuyo apuntador vive en:

- `<user-home>/Developer/claude/code-projects/WikiForge/projects/visual-paradigm-iweb-afg/manifest.json`
- `<user-home>/Developer/claude/code-projects/WikiForge/projects/visual-paradigm-iweb-afg/README.md`

El repo fuente ya tiene `.kgconfig` y `scripts/ingest-wikiforge.sh`. La ruta
preferida no es crear otra KB desde cero, sino actualizar la existente:

```bash
cd "<user-home>/Developer/visual_paradigm/vp codebase"
bash scripts/ingest-wikiforge.sh
# Si Cognee se queda colgado en el grafo completo:
bash scripts/ingest-wikiforge.sh --minimal
```

El script ejecuta `fairlead index` de forma incremental, fuerza que
`.kg/.rag/.memory` se creen en este repo y añade al índice los JSON
estructurados críticos:

- `specs/**/*.json`
- `visual-paradigm-all-class-diagrams-export.json`

Como `docs/**/*.md` forma parte de los globs por defecto, este archivo `95`
entra en la ingesta sin necesitar una KB nueva.

Estado verificado en esta ejecución:

| Parte | Estado |
|---|---|
| Manifest WikiForge | Actualizado con este informe y la guía breve del alumno |
| Script de ingesta | Corregido para no resolver el git root padre `<user-home>/Developer`; añade modo `--minimal` |
| Carpetas RAG locales | Creadas en este repo: `.kg`, `.rag`, `.memory` |
| Ingesta Cognee completa | Iniciada; se quedó en `extract_graph_and_summarize` hasta timeout de herramienta |
| Ingesta Cognee mínima | También alcanza `extract_graph_and_summarize`, pero el grafo queda vacío |
| Smoke test RAG | Ejecutado; `fairlead ask` devuelve `empty knowledge graph`, por tanto no se marca como indexado |
| RAG local mínimo | Verificado con `scripts/rag-local-minimal.py`; recupera contexto real con `bge-m3` |

Por tanto, se puede considerar integrada la documentación en el proyecto
WikiForge, pero no debe afirmarse que el grafo RAG esté materializado hasta que
`bash scripts/ingest-wikiforge.sh` termine y pase un `fairlead ask` de humo.
El script elimina `.kg/last_index.json` si el smoke test no recupera contexto.
Logs relevantes:

- Ingesta completa: `<user-home>/.cognee/logs/2026-05-22_18-22-13.log`
- Ingesta mínima: `<user-home>/.cognee/logs/2026-05-22_18-50-08.log`
- Smoke test vacío: `<user-home>/.cognee/logs/2026-05-22_18-57-47.log`

Ruta local verificada mientras Cognee queda bloqueado:

```bash
python3 scripts/rag-local-minimal.py build
python3 scripts/rag-local-minimal.py smoke
```

Resultado observado: `built 316 chunks -> .rag/local_minimal_index.json` y
`SMOKE OK: local RAG retrieved BDBOL class-count context`. El primer chunk
recuperado procede de `90-trazabilidad.md` y contiene la afirmación canónica:
BD tiene **8 clases persistentes** y **8 asociaciones simples**.

Preguntas de smoke test recomendadas tras indexar:

```bash
fairlead ask "resume el método clic-a-clic AFG para auditar BD gest BDBiblio"
fairlead ask "qué propiedades de BDBOL fueron verificadas por UI y cuáles por JSON"
fairlead ask "cómo modelo en Vista Lógica una selección por enlace con ids"
```

## 15. Cómo empaquetarlo como skill, plugin o MCP después

Esta entrega deja una skill local de borrador en
skills/iweb-afg-vp-computer-use/SKILL.md. No está instalada globalmente ni
crea un plugin/MCP activo; solo captura el método para que otro agente pueda
aplicarlo a nuevos enunciados o repetir la demo visual con Computer Use.

### Skill local

- Skill creada: iweb-afg-vp-computer-use.
- Mantiene SKILL.md corto: cuándo usarla, workflow de análisis, gate de UI,
  evidencias y advertencias VP macOS.
- Las matrices largas siguen en 95, 97 y 98; la skill solo apunta a ellas.
- Incluye evals/evals.json con 3 prompts realistas para validar el disparo.

### Plugin

- Crear plugin solo si se quieren distribuir varias skills relacionadas:
  generación, auditoría, recuperación de `.vpp`, revisión visual y export.
- Seguir progressive disclosure: una skill para auditoría, otra para generación,
  referencias compartidas para canon AFG.

### MCP

- Solo compensa si se quiere operar Visual Paradigm de forma programática y
  reusable.
- El servidor debería exponer acciones semánticas, no clicks ciegos:
  `analyze_vpp`, `validate_class_diagram`, `export_diagrams`,
  `open_project`, `route_association`, `apply_layout`.
- La UI de VP seguiría siendo verificación final, no fuente única de verdad.

## 16. Regla final para aplicar a cualquier enunciado

La pregunta clave no es "qué clases se me ocurren", sino qué pide cada capa:

- Si el elemento debe persistir como dato estable del sistema, va al BD.
- Si el elemento aparece porque el usuario navega, introduce datos, consulta,
  selecciona o recibe una respuesta, va a la Vista Lógica.
- Si un identificador viaja por un enlace, no se esconde: se modela como
  `«link parameter»`.
- Si una pantalla contiene un formulario, el rombo blanco está en la pantalla.
- Si una pantalla lista filas repetidas, el rombo negro está en el listado.
- Si algo no se puede justificar con el enunciado o con una regla AFG, no se
  inventa.
