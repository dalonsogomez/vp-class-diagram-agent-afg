# 60 · Glosario de estereotipos AFG

> Referencia rápida de TODOS los estereotipos que usa la profesora AFG, tanto en clases como en relaciones. Variante española del WAE de Conallen. Si dudas si algo debe llevar estereotipo o no, mira aquí primero.

## 1. Estereotipos de clase (en la Vista Lógica)

| Estereotipo | Escritura exacta | Qué representa | Ejemplo BDBOL | Tiene atributos? |
|---|---|---|---|---|
| Página cliente | `«página cte»` | Página HTML que el usuario ve (estática o construida). Incluye listados, menús, mensajes. | `Menu Entrada Mbro`, `mostrar listado ref Tabla Mbro` | A veces (datos de cabecera) |
| Página servidor | `«página servidor»` | Lógica de servidor (JSP/PHP/Servlet/Controller). Procesa, valida, consulta BD. | `validar mbro`, `consultar ref bd uni mbro` | No suele |
| Formulario HTML | `«formulario HTML»` | Formulario de entrada de datos embebido en una página cte. | `intro_user_clave_mbro`, `confirmar baja` | Sí (campos del form) |
| Link parameter | `«link parameter»` | Parámetros que viajan en un enlace (GET) o submit (POST). | `mbro seleccionado`, `ref_baja` | Sí (los ids que viajan) |
| (sin estereotipo) | — | Bloque de datos repetido dentro de un listado (representa una fila). | `datos referencia Tabla Mbro` | Sí (columnas de la fila) |

### Notas estilísticas

- **Tildes obligatorias**: `«página`, no `«pagina».
- **Minúsculas**: `«página cte»`, no `«Página CTE»`.
- **HTML en mayúsculas**: `«formulario HTML»` (excepción).
- **Espacios respetados**: `«página cte»`, `«página servidor»`, `«link parameter»`.

## 2. Estereotipos de relación

| Estereotipo | Escritura | Cuándo | Origen → Destino | Ejemplo |
|---|---|---|---|---|
| `«link»` | `«link»` | Navegación de una página a otra (GET puro o enlace) | página cte → página cte/servidor | `mostrar listado ref Tabla Mbro` → `Menu Opc Tabla Mbros` |
| `«submit»` | `«submit»` | Envío de formulario a página servidor (POST) | formulario HTML → página servidor | `intro_user_clave_mbro` → `validar mbro` |
| `«build»` | `«build»` | Página servidor genera una página cte (respuesta) | página servidor → página cte | `validar mbro` → `mensaje mbro incorrecto` |
| `«redirect»` (opcional) | `«redirect»` | Redirección HTTP 3xx | — | (no aparece en BDBOL pero existe en WAE estándar) |
| `«include»` (opcional) | `«include»` | Inclusión de fragmento (JSP include) | — | (no aparece en BDBOL) |

### Abreviaturas observadas en el PDF

A veces, cuando una etiqueta no cabe, VP la trunca a `«submit...»`, `«build...»`, `«link...»`. Es solo cuestión de zoom; el modelo real lleva el estereotipo completo.

## 3. Aggregations (no son estereotipos, son tipos de asociación UML)

| Tipo | Notación visual | Cuándo | Lado del rombo | Ejemplo |
|---|---|---|---|---|
| Shared (compartida) | Rombo blanco/vacío | Una página cte CONTIENE un formulario | En la PÁGINA, no en el formulario | `mbro existente` ◇— `intro_user_clave_mbro` |
| Composite (compuesta) | Rombo negro/lleno | Una página de listado COMPONE filas de datos repetidas | En el LISTADO, no en los datos | `mostrar listado ref Tabla Mbro` ◆— `datos referencia Tabla Mbro` |

> **Regla mnemotécnica**: el rombo va en quien "contiene" o "compone". Si tienes dudas, hazte la pregunta "¿quién tiene a quién en su interior?" — la respuesta es el lado del rombo.

## 4. AssociationClass — caso especial: `«link parameter»`

Los `«link parameter»` se dibujan como **clases que cuelgan del centro de una asociación** mediante una **línea discontinua perpendicular** (notación UML estándar de AssociationClass).

```
A ────────────────────── B
            │ (línea discontinua)
            │
       ┌────┴────┐
       │ «link   │
       │  param» │
       │ ────────│
       │ id_x    │
       │ id_y    │
       └─────────┘
```

Visualmente: parecen "colgar" del centro de la línea entre las dos clases A y B.

**En Visual Paradigm**:
- Si haces click en el **centro** de la asociación A↔B, ves la asociación + su AssociationClass.
- Si haces click cerca del **extremo** (cerca de A o cerca de B), ves las propiedades del extremo (multiplicidad, rol, navegabilidad, aggregation).

## 5. Reglas de colores (no son estereotipos pero forman parte del estilo)

| Elemento | Color |
|---|---|
| Fill de cualquier clase (BD y VL) | `rgb(122, 207, 245)` azul claro |
| Foreground del header | Negro |
| PK row (BD): fondo | Blanco `rgb(255, 255, 255)` |
| FK row (BD): foreground texto | Rojo `rgb(255, 0, 0)` |
| Estereotipos (VL) | Negro sobre azul |

## 6. Qué NO usar

- ❌ `«persistent»` o `«entity»` en clases BD. Las clases BD van **sin estereotipo**.
- ❌ Estereotipos en asociaciones del BD. Las BD van con asociaciones limpias.
- ❌ Aggregations en el BD. Solo en Vista Lógica.
- ❌ `«page»`, `«server page»`, `«HTML form»` (en inglés). Usar siempre en español.
- ❌ `«link parameter»` como atributo de una clase. Va como **AssociationClass** colgando del centro.

## 7. Ejemplos canónicos (extraídos del BDBOL)

```
Página cte:        Menu Entrada Mbro
Página servidor:   validar mbro
Formulario HTML:   intro_user_clave_mbro (campos: user, clave)
Link parameter:    mbro seleccionado (NIF_mbro, id_uni)
Fila de datos:     datos referencia Tabla Mbro (id_ref, título, autores)

Relación link:     Menu Entrada Mbro ─«link»→ mbro existente
Relación submit:   intro_user_clave_mbro ─«submit»→ validar mbro
Relación build:    validar mbro ─«build»→ mensaje mbro incorrecto

Aggregation shared (rombo blanco): mbro existente ◇— intro_user_clave_mbro
Aggregation composite (rombo negro): mostrar listado ref Tabla Mbro ◆— datos referencia Tabla Mbro
AssociationClass: (validar mbro → Consultar Ref Tabal Mbro) + mbro seleccionado colgando del centro
```
