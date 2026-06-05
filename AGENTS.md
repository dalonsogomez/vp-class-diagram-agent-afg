# AGENTS.md

This repository contains a Python MCP server plus a Visual Paradigm Open API
plugin for generating editable UML ClassDiagram projects.

## Working Rules

- Do not commit local virtual environments, caches, backups or generated retry
  artifacts.
- Keep `.vpp` outputs native and editable; PlantUML or screenshots are only
  secondary review artifacts.
- Preserve the JSON spec contract in `schema/class_diagram_spec.schema.json`.
- When changing generation behavior, add or update focused tests under `tests/`.
- Use explicit Git paths when staging; do not use `git add .` in mixed
  worktrees.

## Important Paths

- `src/vp_class_diagram_agent/`: MCP server and generation logic.
- `plugin/`: Java Visual Paradigm importer/exporter plugin.
- `scripts/`: macOS build/install/run helpers.
- `examples/pud-uml-profesora/`: final corrected Visual Paradigm examples.
- `courseware/`: AFG/IWEB modelling method and support material.
