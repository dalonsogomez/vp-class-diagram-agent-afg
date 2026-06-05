# 90 · Trazabilidad — cada afirmación → su fuente

> Auditoría de fuentes para esta KB. Cada conjunto de afirmaciones se mapea a un archivo del repo o a una herramienta usada.

## 1. Fuentes primarias (archivos)

| Fuente | Tipo | Ubicación | Para qué |
|---|---|---|---|
| `bd_bibloograficas_IWEB.pdf` | Enunciado | raíz del repo | Texto íntegro del problema BDBOL |
| `Gestion_BDBIblio (ref-profesora).vpp` | Proyecto VP | raíz | Archivo original modelado por la profesora |
| `Gestion_BDBIblio (todos los diagramas).vpp` | Proyecto VP variante | raíz | Variante con todos los diagramas |
| `BD gest BDBiblio.pdf` | Render PDF | raíz | Diagrama BD tal como se entrega |
| `BD gest BDBiblio.png` | Render PNG | raíz | Imagen del diagrama BD |
| `vista LÓGICO Gestión TablaREfMbro.pdf` | Render PDF | raíz | Diagrama Vista Lógica tal como se entrega |
| `vista LÓGICO Gestión TablaREfMbro.png` | Render PNG | raíz | Imagen de la Vista Lógica |
| `visual-paradigm-all-class-diagrams-export.json` | Export estructurado | raíz | Datos crudos de los 2 diagramas extraídos del `.vpp` |
| `xml-ref_profesora/project.xml` | XML interno VP | subcarpeta | Estructura interna del `.vpp` |
| `specs/bdbol-afg-spec.json` | Spec sintetizada | `specs/` | Verdad estructurada que sirve para validar contajes |
| `docs/bdbol-afg-diagram-method.md` | Método previo | `docs/` | Análisis hecho en sesión anterior |
| `docs/knowledge-base/95-analisis-clic-a-clic-vp-afg.md` | Informe operativo | `docs/knowledge-base/` | Matrices completas, razonamiento enunciado→UML y protocolo clic-a-clic |
| `docs/knowledge-base/96-guia-alumno-computer-use-vp-afg.md` | Guía pedagógica | `docs/knowledge-base/` | Recorrido breve con Computer Use/cursor visible para explicar al alumno |
| `docs/knowledge-base/97-mapa-clics-computer-use.md` | Mapa operativo | `docs/knowledge-base/` | Coordenadas de clic y recorrido reproducible por cursor |
| `docs/knowledge-base/98-guion-sesion-computer-use.md` | Guion docente | `docs/knowledge-base/` | Narración completa para ejecutar el recorrido con Computer Use ante un alumno |
| `docs/knowledge-base/99-evidencia-ui-computer-use-2026-05-22.md` | Evidencia UI | `docs/knowledge-base/` | Estado real de Visual Paradigm con CUA/Computer Use y gate previo al recorrido |
| `docs/knowledge-base/visual-paradigm-click-map-afg.json` | Mapa estructurado | `docs/knowledge-base/` | Coordenadas, propiedades y racionales por clase/relación |
| `Tema2_IWeb.pdf` | Material de clase | raíz | Tema 2 IWeb |
| `Tema3_ModeladoWeb_AFG.pdf` | Material de clase | raíz | Tema 3 Modelado Web AFG |
| `Resumen_Modelado_WEB_final.pdf` | Material de clase | raíz | Resumen final modelado web |
| `ExamenZacariasPDF.pdf` | Examen alumno | raíz | Ejemplo histórico de examen |
| `VP_Users_Guide.pdf` | Manual oficial | raíz | Guía oficial Visual Paradigm |

## 2. Fuentes secundarias (herramientas y skills)

| Herramienta | Uso | Estado |
|---|---|---|
| Skill `iweb-class-diagrams` | Generación genérica de diagramas | Vigente; usa MCP `vp-class-diagram-agent` |
| Skill `iweb-afg-vpp` | Generación `.vpp` estilo AFG | Vigente |
| Skill `iweb-afg-puml` | Generación `.puml` estilo AFG (PlantUML) | Vigente |
| MCP `vp-class-diagram-agent` | Validación + aplicación VP | Vigente |
| MCP `vp-bridge` | Import `.puml` a `.vpp` y preview | Vigente |
| MCP `Granola` | Búsqueda de notas de clase | Consultada — nota específica NO disponible |
| Cowork `computer-use` | Inspección visual de VP | Usada con limitaciones (ver `80-troubleshooting`) |
| WikiForge/Fairlead | Registro de esta KB en RAG | Manifest actualizado; Cognee vacío; RAG local mínimo verificado con `bge-m3` |
| OpenAI Developers docs — Computer Use | Uso correcto de Computer Use en Codex | Consultada para permisos, alcance y forma de invocación `@Computer` |
| MCP `vp-class-diagram-agent.analyze_visual_paradigm_project` | Verificación estructural fresca del `.vpp` | Generó análisis `vpp_1c20f5e5b8d3` |

## 3. Afirmaciones clave y de dónde salen

| Afirmación | Fuente |
|---|---|
| BD tiene **8 clases persistentes** | `specs/bdbol-afg-spec.json` sec. `bd.classes` + `BD gest BDBiblio.pdf` visual |
| BD tiene **8 asociaciones simples** | `specs/bdbol-afg-spec.json` sec. `bd.associations` |
| VL tiene **31 clases semánticas** | `specs/bdbol-afg-spec.json` sec. `vl.semantic_class_count` |
| VL tiene **5 link parameters** | `specs/bdbol-afg-spec.json` sec. `vl.link_params` |
| VL tiene **27 relaciones** | `specs/bdbol-afg-spec.json` sec. `vl.associations` |
| Fill class color `rgb(122, 207, 245)` | `visual-paradigm-all-class-diagrams-export.json` (campo `background` de cada Class) |
| PK fondo blanco | `visual-paradigm-all-class-diagrams-export.json` (campo `background` del atributo PK) |
| FK foreground rojo | `visual-paradigm-all-class-diagrams-export.json` (campo `foreground` del atributo FK) |
| Estereotipos en español (`«página cte»` etc.) | `visual-paradigm-all-class-diagrams-export.json` (campo `stereotypes`) + `vista LÓGICO Gestión TablaREfMbro.pdf` visual |
| Aggregation shared para form en página cte | spec `vl.associations[*].aggregation` + render PDF |
| Aggregation composite para fila de datos | spec `vl.associations[*].aggregation` + render PDF |
| Nota relacional `Tabla=@PK+attr` | `BD gest BDBiblio.pdf` (esquina inferior izquierda) |
| Operaciones ocultas en BD entregable | Comparación `.vpp` (operaciones presentes) vs `BD gest BDBiblio.pdf` (no se ven) |
| Visual Paradigm muestra exactamente 2 Class Diagrams BDBOL en la galería | Computer Use/CUA sobre VP 17.3: `BD gest BDBiblio` y `vista LÓGICO Gestión TablaREfMbro` |
| Visual Paradigm puede quedar cargado pero no clicable por Computer Use | `99-evidencia-ui-computer-use-2026-05-22.md`: ventana `Gestion_BDBIblio - Visual Paradigm Professional` fuera de pantalla y `cgWindowNotFound` |
| Computer Use requiere permisos Screen Recording y Accessibility y debe usarse en tareas GUI acotadas | OpenAI Developers docs, `/codex/app/computer-use` |
| Multiplicidad unilateral (solo destino) | `specs/bdbol-afg-spec.json` sec. `bd.visual_rules.source_multiplicity_policy` |
| Click derecho macOS errático en VP | Sesión Computer Use 2026-05-17 (ver tarea #6) |
| VibeNotch bloquea menús superiores | Error reportado en sesión 2026-05-17 |
| Nota Granola NO disponible | `mcp__granola__list_meetings`: solo 3 notas (16-may-26), ninguna con título "Modelado UML y BD para tres enunciados"; carpeta "vp" con 0 notas |

## 4. Decisiones de baja confianza (a revisar)

| Decisión | Razón de baja confianza |
|---|---|
| `Miembro_Uni.cargo` no modelado | El enunciado lo menciona; podría faltar como atributo. El spec lo simplifica. |
| `registrar ref alta tabla Ref Mbro` como página servidor | Estereotipo no observado en JSON; inferido por nombre y posición en flujo. |
| Algunas asociaciones VL con `«link»` no observable en JSON | El export JSON no siempre preserva el estereotipo de relación; inferido por presencia de `«link parameter»` adjunto. |
| Inconsistencias menores entre nota relacional y atributos de clase (`cod_bd` vs `id_bd`, `nom_b` vs `nom_bd`) | Aparecen así en el PDF original; se asumen intencionales del estilo de la profesora. |

## 5. Histórico de cambios de esta KB

| Fecha | Cambio | Autor |
|---|---|---|
| 2026-05-17 | Creación inicial de la KB completa (00-90) | Sesión Claude (auto) |
| 2026-05-22 | Añadido informe 95 clic-a-clic + actualización WikiForge/Fairlead | Codex |
| 2026-05-22 | Añadida guía 96 para alumno con Computer Use/cursor visible | Codex |
| 2026-05-22 | Añadido modo `--minimal` al script RAG; smoke test detecta grafo vacío | Codex |
| 2026-05-22 | Añadido `scripts/rag-local-minimal.py`; smoke test local recupera contexto BDBOL | Codex |
| 2026-05-22 | Añadido mapa de clics Computer Use generado desde export VP | Codex |
| 2026-05-22 | Añadido guion docente 98 para ejecutar y narrar el recorrido completo con Computer Use | Codex |
| 2026-05-22 | Añadida evidencia UI 99: VP cargado pero ventana fuera de pantalla / `cgWindowNotFound` | Codex |
| 2026-05-22 | Ampliada evidencia 99: `activate`, `Show All`, `Ctrl+Cmd+F` y drag de título no recuperan la ventana | Codex |
| 2026-05-22 | Añadida skill local de borrador `iweb-afg-vp-computer-use` con evals mínimos | Codex |
| (futuro) | Resolver bloqueo Cognee `extract_graph_and_summarize` / grafo vacío | Pendiente |

## 6. Comandos de verificación

```bash
# Verificar conteos
jq '[.bd.classes|length, .bd.associations|length] | @sh' specs/bdbol-afg-spec.json
# → '8 8'

jq '[.vl.pages_client|length, .vl.pages_server|length, .vl.forms|length, .vl.data_rows|length, .vl.link_params|length, .vl.associations|length] | @sh' specs/bdbol-afg-spec.json
# → '12 8 3 3 5 27'

# Verificar colores del export VP
jq '.diagrams[0].classes[0].background' visual-paradigm-all-class-diagrams-export.json
# → [122, 207, 245, 255]

jq '.diagrams[0].classes[0].attributes[0].background, .diagrams[0].classes[0].attributes[0].foreground' visual-paradigm-all-class-diagrams-export.json
# → primer atributo (depende de la clase concreta); buscar uno PK o FK para validar
```
