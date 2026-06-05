---
name: vpp-profesora
description: Generate Visual Paradigm VPP projects in the professor's Spanish web-modeling style from exam statements. Use when asked to analyze a Spanish exam statement and produce the two required UML Class Diagrams, database and logical WAE view, as a Visual Paradigm VPP plus exported diagram images and optional step-by-step explanation.
---

# VPP Profesora

## Goal

Generate a Visual Paradigm project for Spanish "Ingenieria Web" modeling exams in the same style as the professor's BDBiblio reference. The default deliverable is exactly two UML Class Diagrams:

1. `BD <sistema>`: persistent/database class diagram.
2. `vista LOGICO <proceso>`: WAE/Conallen logical view for the selected web workflow.

Use Visual Paradigm CLI as the primary route: generate an importable `project.xml`, run `ImportXML.sh` to create `.vpp`, run `ExportDiagramImage.sh` to export PNGs, and inspect the `.vpp`.

## Required Workflow

1. Read the statement completely. For PDFs, extract text first.
2. Load `references/professor-style.md` for modeling rules and `references/bdbiblio-reference.md` when style precision matters.
3. Produce or refine a JSON spec with the schema used by `scripts/generate_vp_xml.py`.
4. Generate the XML package:

```bash
python3 scripts/generate_vp_xml.py --spec spec.json --out build/xml
```

5. Build the Visual Paradigm project:

```bash
python3 scripts/build_vpp.py --spec spec.json --out-dir build --project-name NombreProyecto
```

6. Validate:

```bash
python3 scripts/inspect_vpp.py build/NombreProyecto.vpp --expect-spec build/spec.normalized.json
```

If Visual Paradigm CLI or Java is unavailable, still deliver the JSON spec and `project.xml`, then state exactly what is missing to create the `.vpp`.

## Spec Shape

Use this shape. Keep names exactly as they should appear in Visual Paradigm.

```json
{
  "project_name": "Gestion_BDBiblio",
  "database_diagram": {
    "name": "BD gest BDBiblio",
    "classes": [
      {
        "name": "BD_Biblio",
        "attributes": [
          {"name": "id_bd", "key": "pk"},
          {"name": "nom_bd"},
          {"name": "precio"},
          {"name": "tema"}
        ]
      }
    ],
    "associations": [
      {
        "from": "BD_Biblio",
        "to": "Contrato",
        "from_multiplicity": "1",
        "to_multiplicity": "0..*"
      }
    ],
    "note": "BD_biblio=@id_bd+nom_bd+tema+precio"
  },
  "logical_diagram": {
    "name": "vista LOGICO Gestion TablaRefMbro",
    "classes": [
      {"name": "Menu Entrada Mbro", "stereotype": "pagina cte"},
      {"name": "intro_user_clave_mbro", "stereotype": "formulario HTML", "attributes": ["user", "clave"]}
    ],
    "associations": [
      {"from": "Menu Entrada Mbro", "to": "intro_user_clave_mbro", "kind": "aggregation"},
      {"from": "intro_user_clave_mbro", "to": "validar mbro", "stereotype": "submit"}
    ]
  }
}
```

Accepted class attributes are either strings or objects with `name`, `key`, and optional `color`. Use `key: "pk"` for identifiers and `key: "fk"` or `color: "red"` for foreign keys.

## Modeling Rules

- Do not invent use-case, activity, component, or sequence diagrams unless the user explicitly asks.
- Do not add SQL types unless the statement demands them. The professor style uses private attributes without types.
- Preserve Spanish names, including professor-style abbreviations such as `mbro`, `uni`, `ref`, `bd`, `cte`, `servidor`.
- Prefer conservative multiplicities: one owner to many details, one parent table to many children, many-to-many via an intermediate class when the relation has dates, state, price, quantity, or identity.
- Use `<<pagina cte>>`, `<<pagina servidor>>`, `<<formulario HTML>>`, `<<link>>`, `<<submit>>`, `<<build>>`, and `<<link parameter>>` in the logical view. In final visible text, restore accents only if the target environment accepts them; the reference assets use `página cte` and `página servidor`.
- Put a relational note under the BD diagram with one line per class and `@` marking primary-key fields.
- If the user requests an explanation, include a Spanish step-by-step Visual Paradigm walkthrough after the generated files are validated.

## Resources

- `references/professor-style.md`: full rules distilled from all project files.
- `references/bdbiblio-reference.md`: canonical reference model extracted from the professor's files.
- `references/visual-paradigm-cli.md`: CLI commands and failure handling.
- `assets/ref-profesora/`: reference XML, supporting data zip, and PNG style captures.
- `scripts/analyze_statement.py`: draft analysis/spec scaffold from a statement.
- `scripts/generate_vp_xml.py`: XML generator from a completed spec.
- `scripts/build_vpp.py`: Visual Paradigm CLI wrapper.
- `scripts/inspect_vpp.py`: read-only `.vpp` validator.
