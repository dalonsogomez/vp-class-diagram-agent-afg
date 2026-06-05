# 20 · Diagrama BD `BD gest BDBiblio` — análisis exhaustivo

> Fuentes: [`BD gest BDBiblio.pdf`](../../BD%20gest%20BDBiblio.pdf), [`BD gest BDBiblio.png`](../../BD%20gest%20BDBiblio.png), [`visual-paradigm-all-class-diagrams-export.json`](../../visual-paradigm-all-class-diagrams-export.json), [`specs/bdbol-afg-spec.json`](../../specs/bdbol-afg-spec.json) sec. `bd`.

## 1. Propósito

Modelar **las clases persistentes** del sistema BDBOL — las que se convierten en tablas SQL. Es la traducción del modelo entidad-relación a UML, con la convención visual de la profesora AFG.

## 2. Conteos canónicos

| Métrica | Valor | Verificación |
|---|---|---|
| Clases persistentes | **8** | spec `bd.class_count`, contables en PDF |
| Asociaciones | **8** | spec `bd.association_count` |
| Entidades | 6 | `BD_Biblio`, `Universidad`, `Miembro_Uni`, `Contrato`, `Factura`, `Referencia_biblio` |
| Tablas asociativas | 2 | `EntradaTabla_ref`, `Linea_factura` |
| Estereotipos | **0** | regla AFG para BD |
| Aggregations | **0** | regla AFG para BD |
| Operaciones visibles | 0 (ocultas) | reglas visuales |

## 3. Clases — tabla completa

### 3.1 Entidades

#### `BD_Biblio`
Representa una base de datos bibliográfica que la organización mantiene y vende.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `id_bd` | PK | id |
| `nom_bd` | regular | string |
| `precio` | regular | money |
| `tema` | regular | string |

#### `Universidad`
Cliente institucional.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `id_uni` | PK | id |
| `nom_uni` | regular | string |
| `cod_uni` | regular | string (el código que la universidad reparte a sus miembros) |
| `responsable` | regular | string |

#### `Miembro_Uni`
Usuario individual (miembro de la comunidad universitaria) registrado.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `NIF_mbro` | PK | id |
| `id_uni` | FK → `Universidad.id_uni` | id |
| `nom_bro` | regular | string |
| `clave_mbro` | regular | string (asignada por el sistema) |
| `user` | regular | string (login) |
| `email` | regular | string |

> Nota: el nombre del atributo PK `NIF_mbro` es elección del modelo (no aparece literal en el enunciado). El enunciado dice "se le asigna un código y clave"; aquí se decide usar el NIF como identificador natural del miembro.

#### `Contrato`
Une universidad y base contratada durante un intervalo.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `id_contrato` | PK | id |
| `id_uni` | FK → `Universidad.id_uni` | id |
| `id_bd` | FK → `BD_Biblio.id_bd` | id |
| `fecha_ini` | regular | date |
| `fecha_fin` | regular | date |

#### `Factura`
Documento de cobro mensual.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `num_fact` | PK | int (numeración anual) |
| `fecha_fact` | regular | date (mes/año) |
| `importe` | regular | money |

#### `Referencia_biblio`
Recurso/entrada dentro de una base bibliográfica.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `id_ref` | PK | id |
| `id_bd` | FK → `BD_Biblio.id_bd` | id |
| `título_ref` | regular | string |
| `autor_ref` | regular | string |
| `tipo_ref` | regular | string |
| `resumen` | regular | text |

### 3.2 Asociativas

#### `EntradaTabla_ref`
Entrada en la tabla personal de referencias de un miembro. PK compuesta.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `id_ref` | PK + FK → `Referencia_biblio.id_ref` | id |
| `NIF_mbro` | PK + FK → `Miembro_Uni.NIF_mbro` | id |

#### `Linea_factura`
Línea de factura que vincula una factura con un contrato facturado. PK compuesta.

| Atributo | Rol | Tipo lógico |
|---|---|---|
| `num_fact` | PK + FK → `Factura.num_fact` | int |
| `id_contrato` | PK + FK → `Contrato.id_contrato` | id |

## 4. Asociaciones — tabla completa

8 asociaciones, todas **simples** (sin aggregation, sin estereotipo). La profesora muestra la multiplicidad sólo en el extremo destino; el origen queda `Unspecified` en el modelo aunque semánticamente sea `1`.

| # | Origen | Destino | Mult. origen (vista) | Mult. destino | Lectura |
|---|---|---|---|---|---|
| 1 | `Universidad` | `Contrato` | (unspecified) | `1..*` | Una universidad tiene contratos. |
| 2 | `BD_Biblio` | `Contrato` | (unspecified) | `0..*` | Una base puede estar en cero o más contratos. |
| 3 | `BD_Biblio` | `Referencia_biblio` | (unspecified) | `1..*` | Una base contiene una o más referencias. |
| 4 | `Universidad` | `Miembro_Uni` | (unspecified) | `0..*` | Una universidad tiene cero o más miembros registrados. |
| 5 | `Factura` | `Linea_factura` | (unspecified) | `1..*` | Una factura tiene una o más líneas. |
| 6 | `Contrato` | `Linea_factura` | (unspecified) | `1..*` | Un contrato puede aparecer en líneas facturadas. |
| 7 | `Referencia_biblio` | `EntradaTabla_ref` | (unspecified) | `0..*` | Una referencia puede aparecer en cero o más tablas personales. |
| 8 | `Miembro_Uni` | `EntradaTabla_ref` | (unspecified) | `0..*` | Un miembro puede guardar cero o más referencias. |

> **Importante:** la asociación `Linea_factura — Factura` lleva además una pequeña etiqueta `mes_fecha_fact` cerca del extremo (rol/qualifier visible en el render). Esto es un detalle estilístico que sólo se ve mirando muy fina la imagen.

## 5. Reglas visuales (estilo profesora)

| Elemento | Regla | Color |
|---|---|---|
| Fondo de la clase | Fill color azul claro | `rgb(122, 207, 245)` |
| Header de la clase | Texto negro sobre fondo azul | — |
| PK (fila atributo) | **Fondo blanco** | `rgb(255, 255, 255)` |
| FK (texto del atributo) | **Foreground rojo** | `rgb(255, 0, 0)` |
| PK + FK (asociativa) | Combina ambas: fondo blanco + texto rojo | — |
| Atributo normal | Texto negro sobre fondo azul (el de la clase) | — |
| Operaciones | **Ocultas** en el PDF entregable | — |
| Estereotipos | **No** se muestran en BD | — |
| Asociaciones | Línea recta, sin estereotipo, sin aggregation | — |
| Multiplicidad | Solo en el destino (origen sin etiqueta) | — |
| Nombre del rol | No se usa | — |

## 6. Nota relacional al pie del diagrama

Es **obligatoria** en el estilo AFG. Va en una **Note shape** anclada en la esquina inferior izquierda. Sintaxis: `Tabla=@PK+attr1+attr2+...`. Las asociativas listan ambas claves con `@`.

```
BD_biblio=@id_bd+nom_bd+tema+precio
Referencia=@id_ref+cod_bd+autor+tipo_ref
Universidad=@id_uni+nom_uni+responsable+cod_uni
Miembro=@NIF_mbro+id_uni+nom_mbro+clave_mbro+user+email
EntradaTablaRef=@NIF_mbro+@cod_ref
Contrato=@id_contrato+id_bd+id_uni+fecha_ini+fecha_fin
Factura=@num_fact+fecha_fact+importe
Linea_fact=@num_fact+@id_contrato
```

> Detalles a notar:
> - Hay pequeñas inconsistencias entre nombres del esquema relacional (`cod_bd`, `cod_ref`, `nom_b`) y los atributos de las clases (`id_bd`, `id_ref`, `nom_bd`). Se conservan como en el original — son parte del estilo de la profesora; no "corregir" en una entrega.
> - El número de líneas (8) coincide con el número de clases.

## 7. Decisiones de modelado a destacar

1. **`EntradaTabla_ref` como entidad asociativa**, no como atributo multivaluado de `Miembro_Uni`. Razón: el enunciado pide guardar constancia para estadísticas y permite añadir/quitar referencias individualmente.
2. **`Linea_factura` como entidad asociativa** con PK compuesta `(num_fact, id_contrato)`. Razón: el enunciado dice "factura sus detalles, es decir, al cobro de qué contratos en particular corresponde cada factura".
3. **`Tarifa` NO se modela como entidad**, va como atributo `precio` de `BD_Biblio`. Simplificación válida porque el enunciado no permite versionar precios en el tiempo.
4. **Numeración de factura desde 1 cada año**: en lugar de modelar PK `(año, num)` se usa `num_fact` simple y se confía en que `fecha_fact` contiene mes/año. Decisión pragmática AFG.
5. **`cod_uni` (código de universidad para miembros)** va como atributo de `Universidad` y se valida cuando un miembro se registra. No hay tabla `códigos` separada.

## 8. Cómo se ve

Mini-mapa del layout (PDF original — coordenadas aproximadas):

```
┌───────────────────────────────────────────────────────────────────┐
│                                                                   │
│                            Linea_factura ——— mes_fecha_fact ——┐   │
│                                |                                  │
│                              id_uni                              │
│                                |                              Factura
│                            Contrato                               │
│  BD_Biblio ——0..*——— Contrato ———1..*——— Universidad             │
│       │                                       │                   │
│      1..*                                    0..*                 │
│       │                                       │                   │
│  Referencia_biblio ——0..*—— EntradaTabla_ref ——0..*—— Miembro_Uni │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │ BD_biblio=@id_bd+nom_bd+tema+precio                         │  │
│  │ Referencia=@id_ref+cod_bd+autor+tipo_ref                    │  │
│  │ Universidad=@id_uni+nom_uni+responsable+cod_uni             │  │
│  │ ...                                                         │  │
│  └─────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────┘
```

## 9. Validación cuantitativa

```bash
jq '[.bd.classes|length, .bd.associations|length] | @sh' specs/bdbol-afg-spec.json
# → '8 8'
jq '[.bd.classes[].kind] | group_by(.) | map({(.[0]): length}) | add' specs/bdbol-afg-spec.json
# → {"associative_entity":2,"persistent_entity":6}
```
