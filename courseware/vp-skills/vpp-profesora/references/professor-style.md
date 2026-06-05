# Professor Style Reference

## Source Basis

This skill encodes the observed style from the BDBiblio `.vpp`, exported XML/XMI/Excel, rendered PNG/PDF diagrams, `Resumen_Modelado_WEB_final.pdf`, `Tema3_ModeladoWeb_AFG.pdf`, `Tema2_IWeb.pdf`, `ExamenZacariasPDF.pdf`, and `SOL_Bicis_Ayuntamiento.md`.

## Deliverable Contract

- Produce exactly two UML Class Diagrams by default.
- Diagram 1 is the persistent database view, named `BD <sistema>`.
- Diagram 2 is the logical WAE design view, named `vista LOGICO <proceso>`.
- Use Visual Paradigm class shapes, not ERD table shapes.
- Keep attributes private and normally untyped.
- Show multiplicities on important associations.
- Prefer a clear professor-like layout over compact UML density.

## Visual Style

- Class fill color: blue close to RGB `122,207,245`.
- Text and borders: black.
- Primary-key attributes: white row/background when possible.
- Foreign-key attributes: red text when possible.
- Stereotypes appear above page/form/server/link-parameter class names.
- Association labels are short stereotypes such as `<<link...`, `<<submit...`, `<<build...` in the rendered style.
- Database note uses the same blue fill and a folded-corner note shape below the diagram.

## Database Diagram Rules

- Persistent nouns become classes: organizations, users, resources, invoices, reservations, contracts, catalogs, references.
- A relation with its own identity, date, status, price, amount, or operational meaning becomes an intermediate class.
- Many-to-many relations usually become explicit classes even when the statement does not name the table.
- Include foreign keys as attributes in the child/intermediate class when the reference style does so.
- Use direct associations in addition to FK attributes.
- Use one-to-many from owner to dependent entity unless the statement clearly says otherwise.
- Invoice-like structures use header/detail classes, for example `Factura` and `Linea_factura`.
- Naming favors abbreviations used in class examples: `id_`, `cod_`, `num_`, `fecha_`, `NIF_`, `mbro`, `uni`, `ref`, `bd`.
- The note uses compact relational notation:
  - `Clase=@id+campo+campo`
  - Compound primary keys repeat `@` on every key field.
  - Preserve professor-like wording and abbreviations instead of over-normalizing.

## Logical WAE Diagram Rules

- Create `<<pagina cte>>` for menus, messages, list pages, detail pages, confirmation pages, and any screen shown to the user.
- Create `<<formulario HTML>>` for user input. Form attributes are field names, not typed properties.
- Create `<<pagina servidor>>` for validation, consulting, registering, deleting, payment, and any server action.
- Create `<<link parameter>>` classes for values passed in a navigation link. These classes normally have attributes such as `id_ref`, `NIF_mbro`, `id_bd`.
- Use shared aggregation from a client page to the form it contains.
- Use composition from a list page to repeated row/detail data classes.
- Use `<<submit>>` from form to server page.
- Use `<<build>>` from server page to client page produced by the server.
- Use `<<link>>` between client pages or from menu/list choices to server pages.
- Use dashed relation or association-class placement for link parameters.
- Logical view is not a UI mockup. It is a class diagram showing page/form/server/data/link-parameter responsibilities.

## Workflow Selection

When multiple processes exist and the user does not specify one, choose the workflow that best exercises web modeling:

1. Login or user identification.
2. A validation step.
3. A query/listing.
4. A selection with link parameters.
5. An update action such as alta, baja, reserva, pago, or registro.
6. A success or error message.

State the chosen process as an assumption in the final explanation.

## Common Failure Modes To Avoid

- Do not model logical pages as persistent database classes.
- Do not omit FK attributes just because associations exist; the reference includes both.
- Do not make every noun a database class; transient screens, fields, and messages belong in the logical diagram.
- Do not create a single generic `Usuario` if the statement distinguishes roles with different data or behavior.
- Do not remove professor typos or abbreviations from a reference reproduction unless producing a new model where clarity requires it.
- Do not generate only PlantUML, Mermaid, screenshots, or explanations when the user asked for `.vpp`.
