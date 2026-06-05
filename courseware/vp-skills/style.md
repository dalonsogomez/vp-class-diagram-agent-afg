# Estilo visual de la profesora AFG (extraído de `Gestion_BDBIblio__2_.vpp`)

## Colores

### Color de relleno de la clase (BD y Vista Lógica)

- **RGB (122, 207, 245, 255)** — azul claro «cielo». Es el color por defecto del estilo de la profesora; se aplica a TODAS las clases del exemplar.
- En Visual Paradigm: con la clase seleccionada, **Format → Fill Color → Custom…** y pega los componentes RGB.

### Color de los compartimentos por atributo

Visual Paradigm permite poner un color de fondo distinto a cada atributo dentro de la clase. Ese mecanismo es el que la profesora usa para marcar **clave primaria** sin tener que escribir notas `@`.

- **Clave primaria (PK):** el compartimento del atributo lleva *background* **blanco** RGB (255, 255, 255).
- **Clave foránea (FK):** el texto del atributo lleva *foreground* **rojo** RGB (255, 0, 0).
- **Clave primaria + foránea (PK+FK):** ambos a la vez (blanco de fondo y texto rojo). En el exemplar lo verás en `Miembro_Uni.NIF_mbro` y `Referencia_biblio.id_ref`.
- **Atributo normal:** sin overrides; hereda los colores de la clase.

#### Cómo lo aplicas en VP, atributo por atributo

1. Click en la clase para seleccionarla.
2. Click en el nombre del atributo dentro del compartimento de atributos (segundo click, no doble click) — el atributo queda seleccionado de forma individual.
3. **Format → Background Color → Custom…** → introduce 255,255,255 (PK).
4. **Format → Foreground Color → Custom…** → introduce 255,0,0 (FK).
5. Repite para cada atributo PK/FK.

> Nota: si la opción de Background no aparece habilitada, asegúrate de tener seleccionado el atributo individual y no la clase entera.

## Tipografía

- Fuente por defecto del exemplar: **Dialog**, tamaño 11, estilo normal, color negro (0,0,0,255).
- No la cambies salvo que el usuario lo pida.

## Operaciones (getters / setters)

- El exemplar **sí incluye** getter y setter por cada atributo persistente (`getId_bd`, `setId_bd(id_bd)` …) en el modelo, pero **oculta el compartimento de operaciones** en la vista.
- Cómo ocultar: click derecho sobre la clase → **Presentation Options → Class Members Display Options → Hide Operations** (o usar la sub-opción «Hide Operations Compartment»).
- Si el plugin no soporta «Hide Operations» por API, omite las operaciones del spec; lo que importa es que los atributos y relaciones queden bien.

## Visibilidades

- Atributos: **`-` privada** (`visibility: "private"` en el spec).
- Operaciones: **`+` pública** (`visibility: "public"`).

## Aggregation kinds (códigos internos VP)

Cuando el plugin lee el `.vpp`, las relaciones traen un campo `aggregationKind` con un entero. Estos son los que aparecen en el corpus y lo que significan en VP:

| Valor | Significado          | Notación UML | Cuándo usarlo en este estilo |
| ----- | -------------------- | ------------ | ---------------------------- |
| 65    | NONE                 | línea simple | asociación normal BD         |
| 66    | SHARED (Aggregate)   | rombo blanco ◇ | página cliente ◇— formulario HTML |
| 67    | COMPOSITED (Composite) | rombo negro ◆ | página cliente ◆— dato_ref repetido (filas de un listado) |

En el spec, escribe `aggregation: "none"` / `"shared"` / `"composite"` y el plugin las traducirá.

## Direcciones de navegabilidad

- En BD: la profesora deja navegabilidad en *unspecified* (sin flecha). En el spec → `navigable_to: false`.
- En Vista Lógica: la profesora marca navegabilidad **solo en el extremo destino** de los `<<link>>`, `<<submit>>`, `<<build>>`. En el spec → `navigable_to: true` (la flecha apunta del origen al destino).

## Background del diagrama

- Blanco (255,255,255). No lo cambies.

## Tamaño y posición de las clases

- El plugin coloca las clases con un layout automático; está bien dejarlo así. Sólo retoca a mano si dos asociaciones se cruzan de forma que no se entienden.
- Tamaño aproximado de clase: 146 × 207 px en BD; 180 × 90 px en Vista Lógica (sin operaciones).

## Estereotipos disponibles en el exemplar

Los siguientes ya están definidos en `Gestion_BDBIblio__2_.vpp` y, al usar ese archivo como template, se reusan automáticamente:

- Clases: `página cte`, `formulario HTML`, `página servidor`, `página estática`, `página dinámica`, `link parameter`, `pantalla`, `formulario`, `entity`, `boundary`, `control`.
- Asociaciones: `link`, `submit`, `build`, `include`, `Include`, `Extend`.

En `AltaUsuarios.vpp` aparece adicionalmente: `página cliente`, `hoja estilo`, `forward` (creado al vuelo si lo necesita el plugin).

> Si tu enunciado pide explícitamente otro estereotipo (p.ej. `<<forward>>` o `<<hoja estilo>>`), el plugin lo creará automáticamente y se almacenará en el `.vpp` de salida.

## Convenciones de nomenclatura observadas

- **Tablas** (BD): mayúscula inicial, snake_case si es nombre compuesto: `Miembro_Uni`, `Referencia_biblio`, `EntradaTabla_ref`, `Linea_factura`. NO uses CamelCase (ni siquiera en español).
- **Atributos**: minúsculas, snake_case: `id_bd`, `nom_bd`, `precio`, `título_ref`, `NIF_mbro` (sólo `NIF_mbro` rompe la convención porque NIF es siglas — respétalo).
- **Páginas cliente**: minúscula, frase descriptiva: `mostrar listado ref Tabla Mbro`, `Menu Entrada Mbro`, `mensaje mbro existe`.
- **Páginas servidor**: empiezan por verbo: `validar mbro`, `registrar mbro`, `consultar bd Uni Mbro`, `eliminarRef Tabla`.
- **Formularios HTML**: `intro_<contenido>` o `dat_<entidad>_<acción>`: `intro_user_clave_mbro`, `dat_mbro_nuevo`, `confirmar baja`.
- **Link parameters**: nombre descriptivo de lo que selecciona: `mbro seleccionado`, `bd uni mbro`, `ref_alta Tabla`.
