# 30 · Vista Lógica `Gestión Tabla Ref Mbro` — análisis exhaustivo

> Fuentes: [`vista LÓGICO Gestión TablaREfMbro.pdf`](../../vista%20L%C3%93GICO%20Gesti%C3%B3n%20TablaREfMbro.pdf), [`visual-paradigm-all-class-diagrams-export.json`](../../visual-paradigm-all-class-diagrams-export.json), [`specs/bdbol-afg-spec.json`](../../specs/bdbol-afg-spec.json) sec. `vl`.

## 1. Propósito

Modelar **un único proceso** del sistema — el que el enunciado destaca al final como ejemplo de "Diagrama de Secuencias detallado para la gestión completa de la tabla de referencias del miembro". Aquí se usa la **notación WAE de Conallen** para mostrar la navegación entre páginas, los formularios, las llamadas al servidor y los parámetros que viajan por enlace.

## 2. Conteos canónicos

| Métrica | Valor | Fuente |
|---|---|---|
| Clases semánticas | **31** | spec `vl.semantic_class_count` |
| Clases en export JSON (incl. artefactos VP de link parameters) | 36 | spec `vl.export_class_count_including_association_artifacts` |
| Páginas cliente (`«página cte»`) | 12 | spec `vl.pages_client` |
| Páginas servidor (`«página servidor»`) | 7 observadas + 1 inferida = 8 | spec `vl.pages_server` |
| Formularios HTML (`«formulario HTML»`) | 3 | spec `vl.forms` |
| Filas de datos repetidas (sin estereotipo) | 3 | spec `vl.data_rows` |
| Link parameters (`«link parameter»`) | **5** | spec `vl.link_params` |
| Relaciones | **27** | spec `vl.associations` |

## 3. Estereotipos usados (WAE/Conallen, dialecto AFG)

| Estereotipo | Significado | Cuándo |
|---|---|---|
| `«página cte»` | Página HTML construida (pantalla) | Listados, menús, mensajes que el usuario VE |
| `«formulario HTML»` | Formulario embebido en una página cte | Inputs que el usuario rellena |
| `«página servidor»` | Lógica de servidor (JSP/PHP/Servlet) | Validar, registrar, consultar, eliminar |
| `«link parameter»` | Parámetros que viajan en un enlace o submit | Identificadores que mantienen contexto entre pantallas |
| (sin estereotipo) | Bloque/fila de datos repetida dentro de un listado | "datos referencia Tabla Mbro" |

> Nota: la profesora escribe los estereotipos **en español** con tildes y minúsculas (`«página cte»` y no `«client page»`, `«página servidor»` y no `«server page»`).

## 4. Relaciones (asociaciones WAE/Conallen)

| Estereotipo de relación | Cuándo | Notación |
|---|---|---|
| `«link»` | Navegación pura entre páginas | Flecha →, estereotipo `«link»` o "link..." abreviado |
| `«submit»` | Envío de formulario a una página servidor | Flecha del formulario hacia servidor |
| `«build»` | Página servidor genera/devuelve una página cliente | Flecha del servidor hacia la página cte |
| Aggregation `shared` (rombo blanco) | Una página cliente CONTIENE un formulario | El rombo va en el lado de la página, NO del formulario |
| Aggregation `composite` (rombo negro) | Una página de listado COMPONE filas de datos | El rombo va en el lado del listado |
| AssociationClass | `«link parameter»` colgando del centro de una relación | Línea discontinua perpendicular |

## 5. Páginas cliente (12)

| Nombre | Atributos | Función |
|---|---|---|
| `Menu Entrada Mbro` | — | Pantalla inicial; elige existente o nuevo |
| `mbro existente` | — | Contiene `intro_user_clave_mbro` |
| `mbro nuevo` | — | Contiene `dat_mbro_nuevo` |
| `mensaje mbro incorrecto` | — | Login fallido |
| `mensaje mbro existe` | — | Registro duplicado |
| `mensaje_uni_incorrecta` | — | Universidad inexistente al registrar |
| `mostrar user clave mbro` | `user`, `clave_mbro` | Tras registro OK muestra credenciales |
| `mostrar listado ref Tabla Mbro` | `nom_mbro` | Lista la tabla actual del miembro |
| `Menu Opc Tabla Mbros` | — | Opciones sobre la tabla |
| `mostrar ref baja Tabla` | `id_ref`, `título`, `autores` | Pre-confirmación de baja |
| `mostrar listado bd uni mbro` | `cod_uni` | Lista bases contratadas por su universidad |
| `mostrar listado ref bd uni mbro` | `cod_bd`, `nom_bd` | Lista referencias de una base elegida |

## 6. Páginas servidor (8)

| Nombre | Estereotipo observado | Función |
|---|---|---|
| `validar mbro` | `«página servidor»` | Comprueba user/clave |
| `registrar mbro` | `«página servidor»` | Da de alta a un miembro |
| `Consultar Ref Tabal Mbro` | `«página servidor»` | Trae la tabla personal |
| `Consultar Ref Baja` | `«página servidor»` | Trae la referencia a confirmar para baja |
| `eliminarRef Tabla` | `«página servidor»` | Borra la entrada de la tabla |
| `consultar bd Uni Mbro` | `«página servidor»` | Trae bases contratadas por su universidad |
| `consultar ref bd uni mbro` | `«página servidor»` | Trae referencias de la base elegida |
| `registrar ref alta tabla Ref Mbro` | (inferida) | Inserta nueva entrada en la tabla |

> El export JSON no preserva estereotipo en `registrar ref alta tabla Ref Mbro` pero por nombre/flujo es claramente página servidor. La spec lo marca como `inferred_stereotype`.

## 7. Formularios HTML (3)

| Nombre | Atributos | Página que lo contiene | Submit a |
|---|---|---|---|
| `intro_user_clave_mbro` | `user`, `clave` | `mbro existente` (shared) | `validar mbro` |
| `dat_mbro_nuevo` | `NIF_mbro`, `nom_mbro`, `email_mbro`, `clave_uni` | `mbro nuevo` (shared) | `registrar mbro` |
| `confirmar baja` | `respuesta_baja` | `mostrar ref baja Tabla` (shared) | `eliminarRef Tabla` |

## 8. Filas de datos repetidas (3, sin estereotipo)

| Nombre | Atributos | Compuesta por (composite) |
|---|---|---|
| `datos referencia Tabla Mbro` | `id_ref`, `título`, `autores` | `mostrar listado ref Tabla Mbro` |
| `datos bd uni mbro` | `id_bd`, `nom_bd` | `mostrar listado bd uni mbro` |
| `dato ref bd uni mbro` | `id_ref`, `título`, `autores` | `mostrar listado ref bd uni mbro` |

> Estas no llevan estereotipo porque no son ni página ni formulario: son **estructuras de datos** que el listado repite para cada item.

## 9. Link parameters (5)

| Link parameter | Atributos | Sobre la asociación |
|---|---|---|
| `mbro seleccionado` | `NIF_mbro`, `id_uni` | `validar mbro` → `Consultar Ref Tabal Mbro` |
| `ref_baja` | `id_ref`, `NIF_mbro` | `Menu Opc Tabla Mbros` → `Consultar Ref Baja` |
| `uni mbro` | `id_uni`, `NIF_mbro` | `Menu Opc Tabla Mbros` → `consultar bd Uni Mbro` |
| `bd uni mbro` | `id_bd`, `NIF_mbro` | `mostrar listado bd uni mbro` → `consultar ref bd uni mbro` |
| `ref_alta Tabla` | `id_ref`, `NIF_mbro` | `mostrar listado ref bd uni mbro` → `registrar ref alta tabla Ref Mbro` |

> En Visual Paradigm un `«link parameter»` se dibuja como una clase colgando del **centro de la asociación** mediante una **AssociationClass** (línea discontinua perpendicular). Si haces clic en el extremo de la asociación NO la ves; tienes que clicar en el centro.

## 10. Flujo reconstruido (paso a paso)

```
Menu Entrada Mbro
      │
      ├─«link»→ mbro existente ─[shared]→ intro_user_clave_mbro ─«submit»→ validar mbro
      │                                                                   │
      │                                            ┌──«build»→ mensaje mbro incorrecto
      │                                            ├──«link»→ Menu Entrada Mbro (vuelta)
      │                                            └──«link» [mbro seleccionado]→ Consultar Ref Tabal Mbro
      │                                                                              │
      │                                                                              «build»
      │                                                                              ▼
      │                                                                 mostrar listado ref Tabla Mbro
      │                                                                              │
      │                                       ┌──[composite]→ datos referencia Tabla Mbro
      │                                       └──«link»→ Menu Opc Tabla Mbros
      │                                                              │
      │             ┌────────────────────────────────────────────────┤
      │             │                                                │
      │             «link» [ref_baja]                                «link» [uni mbro]
      │             ▼                                                ▼
      │     Consultar Ref Baja                              consultar bd Uni Mbro
      │             │                                                │
      │           «build»                                          «build»
      │             ▼                                                ▼
      │     mostrar ref baja Tabla                          mostrar listado bd uni mbro
      │             │                                                │
      │           [shared]                              ┌─[composite]→ datos bd uni mbro
      │             ▼                                   └─«link» [bd uni mbro]→ consultar ref bd uni mbro
      │     confirmar baja                                                          │
      │             │                                                            «build»
      │           «submit»                                                          ▼
      │             ▼                                                  mostrar listado ref bd uni mbro
      │     eliminarRef Tabla                                                       │
      │                                                       ┌─[composite]→ dato ref bd uni mbro
      │                                                       └─«link» [ref_alta Tabla]→ registrar ref alta tabla Ref Mbro
      │
      └─«link»→ mbro nuevo ─[shared]→ dat_mbro_nuevo ─«submit»→ registrar mbro
                                                                       │
                                          ┌──«build»→ mensaje mbro existe
                                          ├──«build»→ mensaje_uni_incorrecta
                                          └──«build»→ mostrar user clave mbro ─«link»→ intro_user_clave_mbro
```

## 11. Reglas visuales (estilo profesora)

Idénticas al BD en colores y fill, además:

- Estereotipos visibles en **todas** las clases que son página/formulario/parámetro.
- Las flechas de relación llevan estereotipo etiquetado: `«submit»`, `«build»`, `«link»` (a veces se abrevia "build..." si el texto se solapa).
- Los rombos de aggregation están en el lado correcto (página, no formulario/datos).
- Los link parameters cuelgan visualmente con **línea discontinua** del centro de la asociación.

## 12. Por qué hay 36 clases en el export JSON pero 31 semánticas

Visual Paradigm internamente materializa cada AssociationClass como un objeto adicional. Los 5 link parameters generan 5 artefactos extra que el export JSON cuenta como "Class", pero semánticamente son la misma información que ya estaba como `«link parameter»`. Por eso:

- **Para el alumno / la entrega**: 31 clases (las que se ven y se entienden).
- **Para validación automática del export**: 36.

## 13. Validación cuantitativa

```bash
jq '[.vl.pages_client|length, .vl.pages_server|length, .vl.forms|length, .vl.data_rows|length, .vl.link_params|length, .vl.associations|length] | @sh' specs/bdbol-afg-spec.json
# → '12 8 3 3 5 27'
jq '[.vl.pages_client|length] + [.vl.pages_server|length] + [.vl.forms|length] + [.vl.data_rows|length] + [.vl.link_params|length] | add' specs/bdbol-afg-spec.json
# → 31
```
