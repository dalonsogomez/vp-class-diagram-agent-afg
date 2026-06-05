# VP Class Diagram Agent AFG

Reusable local toolkit for generating editable Visual Paradigm `.vpp` projects
with UML `ClassDiagram` diagrams from structured JSON specs.

The repository packages the workflow used for the AFG / IWEB course style:

- database/entity relationship diagrams represented as UML Class Diagrams;
- WAE / Conallen logical views represented as UML Class Diagrams;
- Visual Paradigm native `.vpp` output, not screenshots or PlantUML as final
  delivery;
- validation, analysis and export helpers for checking generated projects.

It includes the corrected Servigrua and RRII Erasmus examples under
`examples/pud-uml-profesora/`.

## What Is Included

- `src/vp_class_diagram_agent/`: Python MCP server and generation helpers.
- `plugin/`: Visual Paradigm Open API Java plugin that imports
  `ClassDiagramSpec.json` into native editable diagrams.
- `schema/class_diagram_spec.schema.json`: JSON contract for diagrams.
- `scripts/`: build, install and run helpers for macOS Visual Paradigm.
- `tests/`: Python tests for validation, export and VPP analysis logic.
- `resources/`: Visual Paradigm templates and reference resources.
- `courseware/`: AFG/IWEB knowledge base, local skills and modelling rules.
- `examples/pud-uml-profesora/`: final corrected specs, generated `.vpp`
  files, PNG/PDF exports and verification guide.

## Requirements

- macOS.
- Python 3.10 or newer.
- Visual Paradigm Desktop, tested with Visual Paradigm Professional 17.3.
- Java/OpenAPI jars bundled inside the Visual Paradigm app.
- Optional: an MCP client such as Codex, Claude Desktop or another local agent
  runner.

The Python package intentionally has no external runtime dependencies in
`pyproject.toml`.

## Install For Local Development

```bash
cd vp-class-diagram-agent-afg
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m pytest
```

You can also run without installation:

```bash
PYTHONPATH=src python3 -m vp_class_diagram_agent
```

## Build And Install The Visual Paradigm Plugin

The scripts expect Visual Paradigm at `/Applications/Visual Paradigm.app`.

```bash
scripts/build_plugin.sh
scripts/install_plugin.sh
```

The install script copies the built plugin to:

```text
~/Library/Application Support/VisualParadigm/plugins
```

Restart Visual Paradigm after installing the plugin.

## MCP Configuration Example

Use an absolute path to this repository:

```json
{
  "mcpServers": {
    "vp-class-diagram-agent": {
      "command": "python3",
      "args": [
        "-m",
        "vp_class_diagram_agent"
      ],
      "env": {
        "PYTHONPATH": "/absolute/path/to/vp-class-diagram-agent-afg/src"
      }
    }
  }
}
```

Main MCP tools exposed by the server:

- `validate_class_diagram`
- `create_visual_paradigm_solution_vpp`
- `analyze_visual_paradigm_project`
- `export_visual_paradigm_diagrams`
- `generate_iweb_exam_solution_vpp`
- `export_review_bundle`

## Generate A Visual Paradigm Project

The intended flow is:

1. Create or edit one or more `ClassDiagramSpec.json` files.
2. Validate every spec with `validate_class_diagram`.
3. Build a clean `.vpp` project with `create_visual_paradigm_solution_vpp`.
4. Analyze the generated project with `analyze_visual_paradigm_project`.
5. Export PNG/PDF for review with `export_visual_paradigm_diagrams`.

The examples in `examples/pud-uml-profesora/specs/` are ready-to-use specs.
The generated projects are:

```text
examples/pud-uml-profesora/projects/servigrua_pud_bd_vl_afg_profesora.vpp
examples/pud-uml-profesora/projects/rrii_erasmus_pud_bd_vl_afg_profesora.vpp
```

Each project contains exactly two `ClassDiagram` diagrams: one database view
and one logical WAE view.

## AFG Style Rules Captured

- Class fill: `rgb(122, 207, 245)`.
- Primary keys: white background.
- Foreign keys: red foreground.
- Database diagrams use persistent classes only.
- Database associations have no stereotype and use unilateral multiplicity.
- WAE logical views use Spanish stereotypes such as `pagina cte`,
  `pagina servidor`, `formulario HTML` and `link parameter`.
- WAE associations use `link`, `submit` and `build`.
- HTML forms are shared aggregations from the client page.
- Repeated listing rows are composite parts of the listing page.

## Repository Notes

This public repository is a cleaned package, not a raw dump of a local machine.
It excludes virtual environments, caches, backups, temporary analyses, personal
memory files and generated retry artifacts. It keeps the toolchain and the
resources needed to reproduce the final Visual Paradigm `.vpp` outputs.

## License

Code in this repository is released under the MIT License. Course/reference
materials included under `resources/` and `courseware/` may have their own
academic or third-party restrictions; check the source context before
redistributing them separately.
