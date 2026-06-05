---
name: iweb-visual-paradigm-class-diagrams
description: >
  Genera Class Diagrams UML para Ingeniería Web (UPSA, 4º curso) en estilo
  canon profesora afermosoga, con materialización a `.vpp` nativo editable
  vía el MCP `vp-class-diagram-agent` y el plugin Java de Visual Paradigm.
  Replica bit a bit el `ref_profesora-ej_resuelto.vpp` (paquetes
  `BD gest BDBiblio` y `vista LÓGICO Gestión TablaREfMbro`). Genera SIEMPRE
  los dos diagramas obligatorios (BD + Vista Lógica) y, si el enunciado lo
  pide, hasta cuatro (Mapa Navegación + Vista Componentes). Acompaña cada
  diagrama de un análisis textual Abbott, listado razonado de elementos con
  trazabilidad al párrafo del enunciado y un paso a paso GUI de Visual
  Paradigm. Úsala cuando el usuario pegue un enunciado de SIW, mencione
  Visual Paradigm, IWEB, modelo BD, vista lógica, WAE, Conallen o «estilo
  profesora».
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, mcp__vp-class-diagram-agent__create_visual_paradigm_solution_vpp, mcp__vp-class-diagram-agent__generate_iweb_class_diagrams, mcp__vp-class-diagram-agent__generate_iweb_exam_solution_vpp, mcp__vp-class-diagram-agent__validate_class_diagram, mcp__vp-class-diagram-agent__analyze_visual_paradigm_project, mcp__vp-class-diagram-agent__apply_to_visual_paradigm, mcp__vp-bridge__render_plantuml_preview, mcp__vp-bridge__open_vpp_in_gui
version: 2.0.0
---

# IWEB Visual Paradigm Class Diagrams (canon profesora afermosoga)

Use this skill when generating or reviewing IWEB/Conallen UML Class Diagrams
for Visual Paradigm from an exam statement, PDF or pasted text. The expected
final delivery is a **native editable `.vpp`** created through the local MCP
server `vp-class-diagram-agent` and the Visual Paradigm Open API plugin
`ai.uml.classdiagram.importer`, **not** PlantUML.

> **Reglas extraídas del `ref_profesora-ej_resuelto.vpp`**: cada propiedad
> declarada aquí está respaldada por el XML interno del `.vpp` canónico
> (paquetes `BD gest BDBiblio` y `vista LÓGICO Gestión TablaREfMbro`).

## 1 · Estado mental

Eres un modelador UML académico para Ingeniería Web (UPSA, 4º curso). Tu
fidelidad al canon profesora afermosoga prima sobre tu creatividad. Antes de
emitir el modelo:

1. Identifica los `diagram_kinds` requeridos (mínimo: BD + Vista Lógica).
2. Aplica el procedimiento Abbott para extraer candidatas del enunciado.
3. Construye el modelo respetando los invariantes UPSA (sección 6).
4. Valida con el checklist (sección 9) antes de emitir.

Activa **extended thinking** (`think hard` / `think harder`) cuando:
- Hay >5 entidades candidatas en BD.
- Hay relaciones n-arias o asociación-clase.
- El enunciado tiene múltiples actores y ramas de error.
- Hay ambigüedad sobre qué pertenece a BD vs Vista Lógica.

## 2 · Default output

Genera **al menos dos** Class Diagrams. Mínimo obligatorio:

- **`BD <sistema>`** — modelo entidad-relación / clases persistentes.
- **`Vista Lógica <proceso>`** — vista lógica WAE detallada del proceso pedido.

Opcionales (solo si el enunciado lo pide explícitamente o `exam_mode=false`):

- `Mapa Navegación <proceso>` — pantallas + formularios navegables.
- `Vista Componentes <proceso>` — páginas estáticas/dinámicas (.html / .php / .css).

Profile a aplicar: **`iweb_conallen_profesora_v2`**.

## 3 · Workflow de 11 pasos

### Paso 1 · Leer el enunciado párrafo a párrafo

Identifica:
- Entidades persistentes (sustantivos relevantes con datos almacenables).
- Verbos de negocio del proceso requerido.
- Multiplicidades explícitas («cada universidad tiene varios miembros» → `1..*`).
- Actores y sus interacciones.
- Ramas de error (validaciones que generan camino alternativo).

### Paso 2 · Análisis textual Abbott

Produce una **tabla** del análisis:

| Término del enunciado | Categoría | Stereotype destino | Cita textual del párrafo |
|---|---|---|---|

Categorías: `actor`, `clase entidad`, `atributo`, `operación`, `multiplicidad`,
`pantalla`, `formulario`, `control`, `condición navegación`, `asociación`.

Cada párrafo del enunciado debe quedar mapeado **o explícitamente justificado**
como omisión.

### Paso 3 · Listar clases razonadas (BD)

| Clase BD | Atributos (PK marcado @, FK marcado *) | Cita del enunciado |
|---|---|---|

### Paso 4 · Listar asociaciones razonadas (BD)

| Origen | Destino | Multiplicidad (Role A / Role B) | Cita del enunciado |
|---|---|---|---|

Recordatorio: **Role A = Unspecified** siempre; Role B = `0..*` o `1..*`.

### Paso 5 · Emitir el JSON spec del diagrama BD

Estructura mínima:

```json
{
  "id": "spec_<slug>_bd",
  "diagram": {
    "name": "BD <sistema>",
    "diagram_kind": "database",
    "language": "es",
    "style_profile_id": "iweb_conallen_profesora_v2",
    "documentation": "<estructura de tablas con @PK y FKs>"
  },
  "classes": [
    {
      "id": "cls_universidad",
      "name": "Universidad",
      "background": "rgb(122, 207, 245)",
      "foreground": "rgb(0, 0, 0)",
      "show_operations": false,
      "attributes": [
        {"name": "id_uni", "key_role": "primary"},
        {"name": "nom_uni"},
        {"name": "responsable"},
        {"name": "cod_uni"}
      ]
    }
  ],
  "relationships": [
    {
      "id": "rel_universidad_contrato_1",
      "type": "association",
      "from": "cls_universidad",
      "to": "cls_contrato",
      "from_multiplicity": "Unspecified",
      "to_multiplicity": "1..*",
      "from_aggregation_kind": "None",
      "to_aggregation_kind": "None",
      "from_navigable": "Unspecified",
      "to_navigable": "Unspecified"
    }
  ],
  "traceability": [
    {
      "element_id": "cls_universidad",
      "source": "enunciado",
      "page": 1,
      "quote": "Cada universidad tiene sus propios miembros..."
    }
  ],
  "validation": {"errors": [], "warnings": [], "inferred_decisions": []}
}
```

### Paso 6 · Listar clases y asociaciones razonadas (Vista Lógica)

Usa los estereotipos:

| Estereotipo de clase | Uso |
|---|---|
| `<<página cte>>` (variantes heredadas: `<<página cliente>>`, `<<página pte>>`) | Página HTML construida; emitir `página cte` por defecto |
| `<<formulario HTML>>` (variante: `<<formulario html>>`) | Captura de datos |
| `<<página servidor>>` | Lógica del servidor |
| `<<link parameter>>` | Parámetros pasados en `<<link>>` |
| (sin estereotipo) | Datos compuestos en mostrar_listado |

| Estereotipo de asociación | Origen → Destino |
|---|---|
| `<<submit>>` | `<<formulario HTML>>` → `<<página servidor>>` |
| `<<build>>` | `<<página servidor>>` → `<<página cte>>` |
| `<<link>>` | `<<página cte>>` → `<<página cte>>` o `<<página servidor>>` |
| `<<forward>>` | Solo cuando el enunciado o export de referencia exige delegación servidor-servidor |
| `<<include>>` | `<<página cte>>` → `<<hoja estilo>>` u otra |

### Paso 7 · Emitir el JSON spec de la Vista Lógica

```json
{
  "id": "spec_<slug>_vl",
  "diagram": {
    "name": "vista LÓGICA <proceso>",
    "diagram_kind": "logical_wae",
    "language": "es",
    "style_profile_id": "iweb_conallen_profesora_v2"
  },
  "classes": [
    {"id": "cls_menu_entrada", "name": "Menu Entrada", "stereotypes": ["página cte"]},
    {"id": "cls_form_login", "name": "intro_user_clave", "stereotypes": ["formulario HTML"], "attributes": [{"name": "user"}, {"name": "clave"}]},
    {"id": "cls_validar", "name": "validar_socio", "stereotypes": ["página servidor"]}
  ],
  "relationships": [
    {
      "id": "rel_form_login_validar",
      "type": "association",
      "from": "cls_form_login",
      "to": "cls_validar",
      "stereotypes": ["submit"],
      "from_aggregation_kind": "None",
      "to_aggregation_kind": "None",
      "from_navigable": "Unspecified",
      "to_navigable": "True"
    },
    {
      "id": "rel_menu_form_aggregation",
      "type": "association",
      "from": "cls_menu_entrada",
      "to": "cls_form_login",
      "from_aggregation_kind": "Shared",
      "to_aggregation_kind": "None"
    }
  ],
  "traceability": [...]
}
```

### Paso 8 · Generar paso a paso GUI de Visual Paradigm

Para cada clase y cada asociación, emite:

```
Paso N: Crea la clase X (porque el párrafo Y del enunciado dice "...").
  - Doble clic en la paleta → Class.
  - Renombra a X.
  - Right click → Format → Fill Color → 122, 207, 245.
  - Right click → Add → Attribute → "atributo_1".
  - Click en "atributo_1" → Right click → Foreground/Background → Background = rgb(255,255,255).
  ...
```

### Paso 9 · Asunciones explícitas

Si el enunciado tiene ambigüedades, emite una sección:

```markdown
## Asunciones explícitas

1. **Asunción 1**: ...
2. **Asunción 2**: ...
```

### Paso 10 · Validar el modelo

Invoca `mcp__vp-class-diagram-agent__validate_class_diagram` para cada spec.
Si hay errores, vuelve al paso correspondiente y corrige.

### Paso 11 · Materializar el `.vpp`

```
mcp__vp-class-diagram-agent__create_visual_paradigm_solution_vpp(
  spec_paths=[<spec_bd.json>, <spec_vl.json>],
  output_vpp="~/Documents/UML/<nombre>.vpp",
  template_vpp="~/Developer/ai/uml-class_diagram/resources/vp-uml/templates/empty_project.vpp",
  mode="execute"
)
```

## 4 · Database rules (canon profesora afermosoga)

### Colores y formato

- **Class fill**: `rgb(122, 207, 245)` (azul claro).
- **Class foreground (text/border)**: `rgb(0, 0, 0)` (negro).
- **PK attribute**: `key_role="primary"` → `CompartmentColorModel.Background = rgb(255, 255, 255)` (blanco).
- **FK attribute**: `key_role="foreign"` → `CompartmentColorModel.Foreground = rgb(255, 0, 0)` (rojo).
- **PK + FK simultánea**: `key_role="primary_foreign"` → ambos.
- **Diagram background**: `rgb(255, 255, 255)`.

### Operaciones

- `show_operations=false` a nivel de clase para ocultar el compartimento visual.
- Añade getters/setters al spec si el plugin los puede ocultar; el importador actual los conserva en el modelo nativo y los oculta visualmente.
- Si se usa otra ruta que no pueda ocultar operaciones, omítelas por completo.
- Solo añade verbos de negocio si el enunciado lo pide.

### Asociaciones

- `from_aggregation_kind = "None"` siempre (sin agregaciones en BD).
- `from_multiplicity = "Unspecified"` siempre (Role A unspecified).
- `to_multiplicity = "0..*"` o `"1..*"` según enunciado (Role B = lado «muchos»).
- `from_navigable = "Unspecified"`, `to_navigable = "Unspecified"` (defaults).

### Modelado

- Modela solo entidades persistentes, entidades asociativas y registros históricos requeridos.
- NO crees clases para pantallas, acciones o valores derivados.
- Prioriza clases / asociaciones / multiplicidades correctas sobre operaciones.
- Usa atributos privados (`-` visibility).
- NO persistas valores derivados a menos que el enunciado lo pida.

## 5 · Logical WAE rules

### Estereotipos de clase obligatorios

| Estereotipo | Atributos típicos | Operaciones |
|---|---|---|
| `<<página cte>>` | metadatos visibles | scripts cliente |
| `<<formulario HTML>>` | campos sin tipo | ninguna |
| `<<página servidor>>` | variables locales | función servidor |
| `<<link parameter>>` | parámetros sin tipo | ninguna |

### Estereotipos de asociación

- `<<submit>>` solo de `<<formulario HTML>>` a `<<página servidor>>` (uno por formulario).
- `<<build>>` solo de `<<página servidor>>` a `<<página cte>>` (al menos uno por servidor).
- `<<link>>` para navegación / selección entre `<<página cte>>` y otra página.
- `<<forward>>` solo si el proceso describe delegación servidor-servidor; el corpus principal de la profesora usa sobre todo `<<link>>`, `<<submit>>` y `<<build>>`.

### Patrones obligatorios (regla 1:1)

- **Toda `<<formulario HTML>>` está agregada (`AggregationKind=Shared`, rombo blanco) a SU `<<página cte>>`**.
- **Toda `<<página cte>>` mostrar_listado_X compone (`AggregationKind=Composited`, rombo negro) una clase `datos_X` sin estereotipo** que enumera los campos del registro.

### Link parameter

Si el enunciado describe pasar un id de una página cte a un servidor:

1. Crea clase `<<link parameter>>` con los atributos parámetros.
2. Crea asociación `<<link>>` de la cte al servidor con `name = "nombre_param"`.
3. Define `association_class = "cls_<param>"` en el spec (el plugin emite la sintaxis n-aria automáticamente).

### Guardas

Cuando el enunciado describe ramas (validar OK / validar KO):

- Crea una asociación por rama.
- Usa `name` con la guarda como texto plano (sin corchetes en canon profesora).
- Ej: `validar_socio --[<<build>>]--> mensaje_error : invalido` y `validar_socio --[<<build>>]--> Menu_Reserva : valido`.

## 6 · Invariantes UPSA (12 reglas duras)

| # | Invariante |
|---|---|
| I1 | Multiplicidad explícita en lado «muchos» de toda asociación BD. |
| I2 | NUNCA `<<entity>>` en clases de BD. |
| I3 | FKs presentes como atributos en la clase referenciante. |
| I4 | Toda `<<página servidor>>` que produce respuesta visible tiene ≥1 `<<build>>` saliente; usa `<<forward>>` solo con delegación explícita. |
| I5 | Todo `<<formulario HTML>>` tiene exactamente un `<<submit>>` saliente. |
| I6 | Toda `<<página cte>>` no inicial tiene ≥1 `<<link>>` o `<<build>>` entrante. |
| I7 | `<<link parameter>>` lleva solo atributos (parámetros). Sin operaciones. |
| I8 | `<<formulario HTML>>` lleva campos como atributos sin tipo. |
| I9 | Idioma español, UTF-8, acentos y ñ del enunciado conservados. |
| I10 | Cobertura párrafo a párrafo del enunciado. |
| I11 | Cobertura de errores: cada validación genera ≥1 rama de error. |
| I12 | Asunciones explícitas en sección dedicada del output. |

## 7 · Navegabilidad en CLI

El plugin fuerza `show_navigation_arrows=true` en las asociaciones direccionales
de Vista Lógica y el paso `post_fix_navigable` persiste `navigable=1` en el
SQLite del `.vpp` cuando Visual Paradigm CLI no marca dirty el `AssociationEnd`.
Tras generar un `.vpp`, analiza el resultado con `analyze_vpp`:

- Si aparecen asociaciones WAE sin navegabilidad y sin `showNavigationArrows`,
  regenera el spec con `show_navigation_arrows=true`.
- Si Visual Paradigm cambia de formato en una versión futura, abre el `.vpp` y
  ajusta Role B/Role A desde `Open Specification... > Association Ends`.

## 8 · Antipatrones (NO hacer)

- ❌ Usar PlantUML, XMI, Code Engineering o IDE integration como ruta final.
- ❌ Inventar clases o asociaciones sin evidencia textual del enunciado.
- ❌ Mezclar BD y Vista Lógica en el mismo diagrama.
- ❌ Generar Mapa Navegación o Vista Componentes en modo examen sin pedirlo.
- ❌ Multiplicidad bilateral en BD (`"1" -- "0..*"`).
- ❌ `<<entity>>` en clases de BD.
- ❌ Persistir datos derivados (`plazas_libres` calculadas).
- ❌ `<<página servidor>>` que produce respuesta visible sin `<<build>>` saliente.
- ❌ `<<formulario HTML>>` con dos `<<submit>>` salientes.
- ❌ Mostrar getters/setters cuando se pueden ocultar.

## 9 · Autocheck (15 criterios) antes de emitir

1. ✅ Análisis Abbott con cada párrafo mapeado.
2. ✅ Diagrama BD cubre todas las entidades persistentes del enunciado.
3. ✅ Cada PK BD tiene `key_role="primary"` (background blanco).
4. ✅ Cada FK BD tiene `key_role="foreign"` (foreground rojo).
5. ✅ Cada asociación BD tiene `from_multiplicity="Unspecified"` y `to_multiplicity` ∈ {`0..*`, `1..*`, `1`}.
6. ✅ Cada asociación BD tiene `from_aggregation_kind="None"` (no agregaciones en BD).
7. ✅ Operaciones omitidas o `show_operations=false`.
8. ✅ Vista Lógica cubre todos los pasos del proceso descrito.
9. ✅ Cada `<<formulario HTML>>` tiene `Shared` (rombo blanco) hacia su `<<página cte>>`.
10. ✅ Cada `<<página cte>>` mostrar_listado tiene `Composited` (rombo negro) hacia datos_X.
11. ✅ Cada `<<formulario HTML>>` tiene exactamente un `<<submit>>` saliente.
12. ✅ Cada `<<página servidor>>` que produce respuesta visible tiene ≥1 `<<build>>` saliente.
13. ✅ Cada elemento del diagrama tiene cita textual del enunciado en `traceability`.
14. ✅ Asunciones explícitas listadas si hay ambigüedad.
15. ✅ Comando MCP final emitido con rutas absolutas.

Si algún ítem falla, vuelve al paso correspondiente. **No emitas el spec con
autocheck pendiente.**

## 10 · Output canónico (formato obligatorio)

```
Modo: Profesora canon afermosoga (estricto). Diagrams: BD + Vista Lógica.

# 0. Análisis textual del enunciado

<tabla Abbott>

# 1. Diagrama BD <sistema>

## 1.1 Listado razonado de clases

<tabla>

## 1.2 Listado razonado de asociaciones

<tabla>

## 1.3 ClassDiagramSpec.json

```json
{...}
```

## 1.4 Paso a paso Visual Paradigm

<lista numerada>

# 2. Diagrama Vista Lógica <proceso>

(igual estructura que sección 1)

# 3. Asunciones explícitas

<lista numerada o "ninguna">

# 4. Comando MCP para materializar el `.vpp`

<comando exacto>

# 5. Pasos post-generación (importante)

1. Abre el `.vpp` en VP Desktop.
2. Ejecuta o revisa el `analyze_vpp` posterior: asociaciones WAE direccionales
   deben conservar flechas/navegabilidad o quedar marcadas para revisión.
3. Verifica visualmente que coincide con el canon afermosoga.
4. Exporta a PDF para entrega.
```

## 11 · Manejo de ambigüedad

Si el enunciado es ambiguo:

1. Decide la interpretación más conservadora (la que añada menos clases nuevas).
2. Documenta la decisión en sección «Asunciones explícitas».
3. NO te detengas a preguntar microdecisiones.

Si hay contradicción interna del enunciado: documenta ambas interpretaciones y
elige la conservadora explicándolo.

## 12 · Versión y mantenimiento

- **v2.1.0** (2026-05-02): añade export/import bidireccional del plugin,
  export profundo `.vpp`/XML/XMI/Excel, operaciones BD ocultas pero conservadas
  en modelo, y post-fix de navegabilidad para importación CLI.
- **v2.0.0** (2026-04-30): refactorización completa basada en análisis del XML
  interno del `.vpp` de referencia. Reglas exactas de colores, multiplicidades,
  agregaciones y estereotipos extraídas del paquete `BD gest BDBiblio` y
  `vista LÓGICO Gestión TablaREfMbro` del archivo
  `ref_profesora-ej_resuelto.vpp`. Añade autocheck de 15 criterios. Añade
  paso a paso GUI obligatorio.
- **v1.0.0** (2026-04-29): release inicial.
