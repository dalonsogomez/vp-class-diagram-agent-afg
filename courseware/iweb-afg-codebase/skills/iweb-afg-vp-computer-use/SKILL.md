---
name: iweb-afg-vp-computer-use
description: Use this skill whenever the user asks to audit, explain, teach, or reproduce Visual Paradigm UML Class Diagrams for IWeb/AFG/Conallen using Computer Use, cursor-visible UI clicks, or the Gestion_BDBIblio professor example. It guides agents through the BD and Vista Logica click flow, the evidence split between UI and VP export/spec, and the recovery gate for Visual Paradigm Java windows on macOS.
---

# IWeb AFG Visual Paradigm + Computer Use

Use this skill to turn the Gestion_BDBIblio professor project into a
cursor-visible lesson: the agent points at classes and associations in Visual
Paradigm, explains why they exist, and uses the export/spec when the Java canvas
does not expose fine properties reliably.

## Source Contract

Work from the repo:

    /path/to/vp-class-diagram-agent-afg/courseware/iweb-afg-codebase

Respect the project contract:

- Do not modify original .vpp files.
- Do not modify xml-ref_profesora/project.xml.
- Do not modify the professor PDFs/PNGs.
- Treat specs/bdbol-afg-spec.json and visual-paradigm-all-class-diagrams-export.json as structural evidence.
- Use the UI to teach and verify visible location, not to invent hidden properties.

## Minimal Reading Order

Read only what is needed:

1. ../../docs/knowledge-base/96-guia-alumno-computer-use-vp-afg.md for the student-facing flow.
2. ../../docs/knowledge-base/97-mapa-clics-computer-use.md for click order and map artifacts.
3. ../../docs/knowledge-base/98-guion-sesion-computer-use.md for narration.
4. ../../docs/knowledge-base/99-evidencia-ui-computer-use-2026-05-22.md if Visual Paradigm is not capturable.
5. ../../docs/knowledge-base/95-analisis-clic-a-clic-vp-afg.md for the full matrix/rationale report.

## Computer Use Gate

Before doing the visual demo, verify:

0. The macOS session is unlocked; a full screenshot must not show Touch ID/password lock screen.
1. Visual Paradigm is the native macOS app, not Parallels/Windows.
2. The project window title contains Gestion_BDBIblio.
3. The window is on screen: list_windows(pid=<VP>) has is_on_screen=true.
4. get_app_state(app="Visual Paradigm") returns a screenshot, not cgWindowNotFound.
5. The screenshot shows the diagram canvas, not only the menu bar.

If the gate fails, stop the visual demo and report the exact failed check. Do
not click blindly. Use 99-evidencia-ui-computer-use-2026-05-22.md and
80-troubleshooting-vp-mac.md to explain recovery.

## Teaching Flow

### BD Diagram

Use BD gest BDBiblio.

Teach the idea first: this diagram contains persistent data only.

Expected coverage:

- 8 classes.
- 8 simple associations.
- Class fill rgb(122,207,245).
- PK attributes with white background.
- FK attributes in red.
- Hidden operations in the deliverable PDF.
- No relation stereotypes or aggregation.
- Relational note with @PK syntax.

For every class, say:

1. What noun/requirement in the statement justifies the class.
2. Which attributes are identifiers, normal fields, and foreign keys.
3. Why it belongs in BD rather than Vista Logica.

For every association, say:

1. Which business phrase connects the two classes.
2. Which multiplicity appears at the destination.
3. Whether the relationship is implemented through a FK or associative class.
4. That BD associations remain simple in the professor style.

### Vista Logica Diagram

Use vista LÓGICO Gestión TablaREfMbro.

Teach the idea first: this diagram models one web process in WAE/Conallen, not
all persistent data.

Expected coverage:

- 31 semantic classes.
- 27 relationships.
- 5 link parameters.
- Class stereotypes: página cte, página servidor, formulario HTML, link parameter.
- Relationship stereotypes: link, submit, build.
- Shared aggregation from client page to form.
- Composite aggregation from listing page to repeated row data.
- AssociationClass/link parameter when ids travel through a link selection.

For every class, say:

1. What screen, form, server action, row, or parameter it represents.
2. Which phrase in the statement triggers it.
3. Why that stereotype is the professor-style choice.

For every relationship, say:

1. Whether the user clicks, submits, or receives a built page.
2. Why link, submit, build, shared, or composite is used.
3. Which data crosses the boundary when a link parameter exists.

## Evidence Labels

Use these labels in the output:

- UI observado: visible in Visual Paradigm during the current Computer Use session.
- Export/spec verificado: confirmed from JSON/spec because the UI did not expose the property or the current VP window was not capturable.
- No verificado por UI actual: the UI gate failed or the element was not accessible in the Java canvas.

## Output Shape

For student-facing answers, keep it short but complete:

- Recorrido: BD and Vista Logica elements clicked or pointed at.
- Por que se modela asi: rationale from statement to UML decision.
- Evidencia: UI observado, Export/spec verificado, No verificado por UI actual.
- Checklist reusable: steps for a new statement.

For full reports, use the structure in 95-analisis-clic-a-clic-vp-afg.md.

## Common Failure Handling

- If cgWindowNotFound appears, do not keep trying random clicks. Ask for the window to be made visible or document the failed gate.
- If the full screenshot shows the macOS lock screen, ask the user to unlock the session before continuing.
- If Visual Paradigm opens a Start Page or wrong project, reopen the native app and use its own Project/Open flow.
- If a class enters inline text edit, press Escape twice and do not save.
- If a .vpp becomes marked dirty after inspection, close without saving unless the user explicitly requested edits.
