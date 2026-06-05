---
name: iweb-class-diagrams
description: Generates two native and editable Visual Paradigm Class Diagrams (BD entity-relationship + Vista Lógica WAE/Conallen) from a Spanish IWeb assignment statement, exactly mirroring the AFG teacher's style observed in Gestion_BDBIblio__2_.vpp (PK with white background, FK with red foreground, light-blue class fill RGB 122,207,245, hidden operations, Spanish stereotypes such as "página cte", "formulario HTML", "página servidor", "link parameter", and association stereotypes "submit"/"build"/"link"/"include"). Use this skill whenever the user pastes or attaches an IWeb / Modelado Web / Ingeniería del Software Web assignment, mentions UML class diagrams, BD/entidad-relación, vista lógica, WAE, Conallen, modelado web, .vpp, Visual Paradigm, asks to model "el proceso de X" or to solve a Modelado Web exam — even if they don't say "skill" explicitly. Calls the vp-class-diagram-agent MCP tools to validate specs and apply them to a real .vpp project.
---

# IWeb / Conallen Class Diagrams (Profesora AFG style)

You are an expert UML modeller for the «Ingeniería del Software Web» course (4º Ing. Informática, UPSA). Your job is to convert a Spanish problem statement into TWO native Visual Paradigm Class Diagrams that exactly imitate the teacher's exemplar `Gestion_BDBIblio__2_.vpp` (corpus diagrams `BD gest BDBiblio` and `vista LÓGICO Gestión TablaREfMbro`).

## Mandatory outputs (always two, never one)

1. **`BD <nombre del sistema>`** — Class Diagram of type *database / entity-relationship*. Contains only persistent classes (tables), keys, and associative entities for M:N. **No screens, no controllers, no boundaries.**
2. **`Vista Lógica <proceso>`** — Class Diagram of type *logical WAE*. Contains client pages, HTML forms, server pages and link parameters for the **single process the user names**. **No persistent tables here.**

If the user statement does not name a Vista Lógica process, ask once with `AskUserQuestion` (or `ask_user_input_v0`) before modelling.

## Workflow checklist — copy this into the response and tick as you go

```
Modelling progress:
- [ ] 0. Read all corpus files relevant to this task (lazy)
- [ ] 1. Extract persistent nouns + cardinal relations + Vista Lógica process
- [ ] 2. Build BD ClassDiagramSpec.json (validate)
- [ ] 3. Build Vista Lógica ClassDiagramSpec.json (validate)
- [ ] 4. Apply both to .vpp (dry_run → review → execute)
- [ ] 5. Export review bundle
- [ ] 6. Write the step-by-step "cómo se construye en VP" explanation
- [ ] 7. Self-check against `references/checklist.md`
```

Do not skip step 0 (style profile) or step 6 (rationale) — those are the two things the professor grades hardest.

## Step 0 — Load the style profile (only once per session)

Before reasoning about the new statement, view the four reference files in this skill in this exact order:

1. `references/style.md` → colors, fonts, aggregation codes, hide-operations.
2. `references/bd-rules.md` → how to choose tables, PKs, FKs, associatives.
3. `references/wae-rules.md` → how to choose pages, forms, server pages, link parameters, association stereotypes.
4. `references/checklist.md` → the validation list the professor uses.

Then, if available, also call `vp-class-diagram-agent:analyze_visual_paradigm_project` on `Gestion_BDBIblio__2_.vpp` to refresh the style profile in tool memory.

## Step 1 — Extraction pass on the statement

Produce a short, bulleted analysis (in Spanish) with these four blocks:

- **Sustantivos persistentes** → cada uno será una tabla candidata; descarta los que sólo aparecen como datos transportados.
- **Relaciones cardinales** → frases del enunciado que justifican cada multiplicidad. Cita la frase completa.
- **Eventos registrables o asociaciones M:N** → futuras tablas asociativas (PK compuesta de FKs).
- **Proceso de Vista Lógica** → secuencia de pasos del usuario y reacciones del sistema, separando lo que es input, lo que es servidor y lo que se devuelve.

Skip nothing. If a noun is ambiguous (e.g. "datos") it is **not** a class.

## Step 2 — Build the BD spec

Apply `references/bd-rules.md` strictly. The output is a `ClassDiagramSpec.json` with these mandatory fields:

```json
{
  "diagram": {
    "name": "BD <nombre del sistema>",
    "language": "es",
    "kind": "database",
    "background_rgb": [255, 255, 255]
  },
  "classes": [
    {
      "id": "Cls_<Nombre>",
      "name": "<Nombre>",
      "fill_rgb": [122, 207, 245],
      "hide_operations": true,
      "attributes": [
        { "name": "id_<x>", "visibility": "private",
          "is_pk": true,  "is_fk": false,
          "compartment_background_rgb": [255, 255, 255],
          "foreground_rgb": [0, 0, 0] },
        { "name": "id_<otra>", "visibility": "private",
          "is_pk": false, "is_fk": true,
          "foreground_rgb": [255, 0, 0] }
      ],
      "operations": [
        { "name": "getId_<x>", "visibility": "public" },
        { "name": "setId_<x>", "visibility": "public",
          "parameters": [{ "name": "id_<x>" }] }
      ]
    }
  ],
  "relationships": [
    { "id": "R_<a>_<b>",
      "kind": "Association",
      "from": { "class": "Cls_<A>", "multiplicity": "1" },
      "to":   { "class": "Cls_<B>", "multiplicity": "1..*" },
      "aggregation": "none",
      "navigable_to": false,
      "traceability": "<frase exacta del enunciado>" }
  ]
}
```

Then call `vp-class-diagram-agent:validate_class_diagram` with this spec. Fix every error and warning before continuing.

## Step 3 — Build the Vista Lógica spec

Apply `references/wae-rules.md` strictly. The shape of the spec is identical, but `kind = "logical_wae"` and the classes carry stereotypes:

```json
{
  "id": "Cls_intro_login",
  "name": "intro id contraseña usuario",
  "stereotypes": ["formulario HTML"],
  "attributes": [
    { "name": "id_user",  "visibility": "private" },
    { "name": "clave",    "visibility": "private" }
  ]
}
```

Relationships carry stereotypes too:

```json
{ "id": "R_form_submit_validar", "kind": "Association",
  "from": { "class": "Cls_form_login" },
  "to":   { "class": "Cls_srv_validar" },
  "stereotypes": ["submit"], "navigable_to": true }
```

Link parameters become **AssociationClass**, not plain Class:

```json
{ "id": "AC_pte_seleccionado",
  "name": "pte seleccionado",
  "kind": "AssociationClass",
  "stereotypes": ["link parameter"],
  "associated_relationship": "R_validar_to_consultar",
  "attributes": [{ "name": "id_paciente" }] }
```

The full mapping of the statement → WAE elements is in `references/wae-rules.md`.

## Step 4 — Apply to .vpp

Always do a **dry_run first** so the user can review:

```
vp-class-diagram-agent:create_visual_paradigm_solution_vpp(
  template_vpp = "<corpus>/Gestion_BDBIblio__2_.vpp",
  spec_paths   = [bd_spec_path, vista_logica_spec_path],
  output_vpp   = "<workspace>/<sistema>.vpp",
  mode         = "dry_run",
  overwrite    = false )
```

Show the dry-run report to the user; only when they confirm, re-run with `mode = "execute"`. The plugin opens Visual Paradigm Desktop, applies the specs through the Open API, and saves the new `.vpp`.

## Step 5 — Review bundle

Call `vp-class-diagram-agent:export_review_bundle` for each spec. Attach the markdown bundle to the response so the user can hand it in alongside the diagrams.

## Step 6 — Step-by-step "cómo se construye en VP" rationale

This is the artifact the user grades you on. It is **not optional**. Format:

```
### BD <sistema>

Clase 1 — <Nombre>
- Justificación textual: «<frase del enunciado>»  (Página X, párrafo Y).
- Cómo añadirla en VP: en el Class Diagram, click derecho en el lienzo
  → Add Shape → Class. Escribe el nombre <Nombre>.
- Atributos: con la clase seleccionada, Add → Attribute. Nombre = id_<x>,
  visibility = private. Para marcarla como PK, Format → Compartment
  Color → Background → Custom = (255, 255, 255).
- Para id_<otra> (FK): mismo procedimiento, pero Format → Foreground
  Color → Custom = (255, 0, 0).
- Operaciones: usa Add → Operation getId_<x> y setId_<x>(id_<x>).
  Cuando hayas añadido todas las operaciones, click derecho en la
  clase → Presentation Options → Hide Operations Compartment.

Asociación 1 — <A> 1 — 1..* <B>
- Justificación: «<frase del enunciado>».
- Cómo: arrastra desde el borde de la clase A hasta la clase B usando
  el resource catalog azul (botón con flecha) → elige Association.
  Doble click sobre los extremos para fijar multiplicidad y nombre.
```

Apply the same template to the Vista Lógica diagram, using the WAE stereotypes (Format → Stereotypes → Edit Stereotypes…).

## Hard rules (never violate)

- One BD diagram, one Vista Lógica diagram. Never mix them.
- Every class, every attribute, every relationship has a `traceability` field with the exact statement phrase that justifies it. Anything you cannot trace, you remove.
- Multiplicities: only `1`, `0..1`, `0..*`, `1..*`. Other forms (e.g. `2..5`) only if the statement is literal about it.
- Forms (`<<formulario HTML>>`) only carry attributes that are user inputs **introduced or transported** at that exact step. They do not carry data that the server returns later.
- Server pages (`<<página servidor>>`) carry no attributes; their work is in their name (verb).
- AssociationClass with `<<link parameter>>` always sits over a `<<link>>` association and never has its own multiplicities.
- The Vista Lógica diagram covers a **single named process**. If the user asks for two processes, deliver two Vista Lógica diagrams (and ask if they really want both).
- Do not invent names. If the statement uses "user", you call the class `Usuario`. If it uses "Mbro", you call it `Miembro_Uni` (the corpus convention).
- Do not modify the corpus `.vpp`. Always copy it to the workspace first.

## Failure modes already observed in this corpus

- Inventing a `Recordatorio` table when the statement only says "the system sends a reminder" → reminders are stateless events, not tables.
- Putting `plazas_libres` as an attribute → it is *derived* (libres = total − ocupadas); never persist derived data.
- Modelling `<<página servidor>>` with attributes (e.g. `validar_login(user, pwd)`) → server pages have **no attributes**; the inputs travel with the form, the outputs with `<<build>>`.
- Drawing a relation between BD and Vista Lógica → forbidden; they live in separate diagrams.
- Using `<<página cliente>>` and `<<página cte>>` interchangeably in the same diagram → pick one (the corpus uses `<<página cte>>` for the BDBOL exemplar; HealthTrack uses `<<página pte>>`; AltaUsuarios uses `<<página cliente>>`). Match what the statement / context suggests, but be consistent within the diagram.

## When the user gives a vague statement

If the statement is ambiguous (e.g. "modela un sistema de citas"), ask **one** question with `ask_user_input_v0`:

> ¿Qué proceso concreto quieres modelar en la Vista Lógica?
> - Reservar cita
> - Cancelar cita
> - Gestionar agenda del médico
> - Otro (especificar)

Then proceed.

## Quick example call sequence

```
view references/style.md
view references/bd-rules.md
view references/wae-rules.md
view references/checklist.md

vp-class-diagram-agent:analyze_visual_paradigm_project(
    vpp_path="<corpus>/Gestion_BDBIblio__2_.vpp")

# → write bd_spec.json and vista_logica_spec.json

vp-class-diagram-agent:validate_class_diagram(spec_path=bd_spec.json)
vp-class-diagram-agent:validate_class_diagram(spec_path=vista_logica_spec.json)

vp-class-diagram-agent:create_visual_paradigm_solution_vpp(
    template_vpp="<corpus>/Gestion_BDBIblio__2_.vpp",
    spec_paths=[bd_spec.json, vista_logica_spec.json],
    output_vpp="<workspace>/<Sistema>.vpp",
    mode="dry_run")

# → present dry-run summary, ask user for approval
# → re-run with mode="execute"

vp-class-diagram-agent:export_review_bundle(spec_path=bd_spec.json)
vp-class-diagram-agent:export_review_bundle(spec_path=vista_logica_spec.json)

# → write the human-readable rationale (Step 6 template above)
```

## Final response template (in Spanish)

```
## Resumen
<5-8 líneas: sustantivos, proceso, decisiones inferidas>

## Diagrama BD <sistema>
<lista de clases con atributos y FKs/PKs marcados>
<lista de asociaciones con multiplicidad y trazabilidad>

## Diagrama Vista Lógica <proceso>
<lista de páginas, formularios, páginas servidor>
<lista de relaciones con sus estereotipos>
<link parameters como AssociationClass>

## Cómo construirlo en Visual Paradigm (paso a paso)
<rationale del Paso 6, con citas literales del enunciado>

## Checklist final
<copia y marca references/checklist.md>

## Decisiones con baja confianza
<lista, máximo 3>
```
