# Publication Manifest

This repository is the cleaned public package of the local Visual Paradigm
ClassDiagram generation workflow.

## Core Tool

- `pyproject.toml`
- `src/vp_class_diagram_agent/`
- `schema/class_diagram_spec.schema.json`
- `plugin/`
- `scripts/`
- `tests/`
- `skills/iweb-visual-paradigm-class-diagrams/`

## AFG / IWEB Knowledge Base

- `courseware/iweb-afg-codebase/`
- `courseware/vp-skills/`
- `resources/vp-uml/`
- `.vp-class-diagram-agent/styles/`

## Final Corrected Examples

- `examples/pud-uml-profesora/specs/servigrua_pud_bd_afg_profesora.json`
- `examples/pud-uml-profesora/specs/servigrua_pud_vl_afg_profesora.json`
- `examples/pud-uml-profesora/specs/rrii_erasmus_pud_bd_afg_profesora.json`
- `examples/pud-uml-profesora/specs/rrii_erasmus_pud_vl_afg_profesora.json`
- `examples/pud-uml-profesora/projects/servigrua_pud_bd_vl_afg_profesora.vpp`
- `examples/pud-uml-profesora/projects/rrii_erasmus_pud_bd_vl_afg_profesora.vpp`
- `examples/pud-uml-profesora/exports/`
- `examples/pud-uml-profesora/reports/guia_ajustes_profesora_granola.md`

## Deliberately Excluded

- `.venv/`
- `__pycache__/`
- `.DS_Store`
- local Git history from source folders
- personal memory files
- temporary review bundles
- retry backups such as `*.bak_*` and `*.vbak`
- OpenCV vendored runtime generated during image checks

The excluded files are not needed to regenerate or inspect the final `.vpp`
projects.
