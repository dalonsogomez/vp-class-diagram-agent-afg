# Knowledge Base — Visual Paradigm IWeb (estilo AFG)

> Base de conocimiento RAG sobre el ejemplo resuelto **BDBOL / Gestion_BDBIblio** de la asignatura Ingeniería Web (4º Informática, UPSA — profesora AFG). Pensada para que cualquier agente IA pueda (a) entender el ejemplo, (b) explicarlo a un alumno, (c) resolver enunciados nuevos siguiendo el mismo estilo.

## Mapa de la KB

| # | Archivo | Para qué |
|---|---|---|
| 00 | [00-overview.md](00-overview.md) | Qué es esto, audiencia, mapa mental rápido |
| 10 | [10-enunciado-bdbol.md](10-enunciado-bdbol.md) | Enunciado íntegro + análisis Abbott (sustantivos→clases, verbos→páginas) |
| 20 | [20-diagrama-bd.md](20-diagrama-bd.md) | El diagrama BD: 8 clases, atributos, asociaciones, nota relacional |
| 30 | [30-diagrama-vista-logica.md](30-diagrama-vista-logica.md) | La Vista Lógica: 31 clases semánticas, link parameters, flujo |
| 40 | [40-metodo-afg.md](40-metodo-afg.md) | Receta paso a paso para resolver cualquier enunciado |
| 50 | [50-plantilla-enunciado-nuevo.md](50-plantilla-enunciado-nuevo.md) | Esqueleto reutilizable + checklist final |
| 60 | [60-glosario-estereotipos.md](60-glosario-estereotipos.md) | Estereotipos AFG (clase y relación) con ejemplo de uso |
| 70 | [70-recorrido-clic-clic-vp.md](70-recorrido-clic-clic-vp.md) | Qué clicar en Visual Paradigm para reproducir/verificar |
| 80 | [80-troubleshooting-vp-mac.md](80-troubleshooting-vp-mac.md) | Bloqueos típicos en macOS + workarounds |
| 90 | [90-trazabilidad.md](90-trazabilidad.md) | Cada afirmación de la KB → su fuente |
| 95 | [95-analisis-clic-a-clic-vp-afg.md](95-analisis-clic-a-clic-vp-afg.md) | Informe exhaustivo: matrices, decisiones UML, evidencia UI y método reusable |
| 96 | [96-guia-alumno-computer-use-vp-afg.md](96-guia-alumno-computer-use-vp-afg.md) | Guía breve para explicar el recorrido con Computer Use y cursor visible |
| 97 | [97-mapa-clics-computer-use.md](97-mapa-clics-computer-use.md) | Mapa de clics reproducible para clases, relaciones y link parameters |
| 98 | [98-guion-sesion-computer-use.md](98-guion-sesion-computer-use.md) | Guion docente para narrar el recorrido completo con Computer Use |
| 99 | [99-evidencia-ui-computer-use-2026-05-22.md](99-evidencia-ui-computer-use-2026-05-22.md) | Evidencia UI real y gate antes de ejecutar el guion con Computer Use |

## Cómo consume esto un agente IA

1. **Si el usuario pega un enunciado nuevo** → leer `40-metodo-afg.md`, luego `50-plantilla-enunciado-nuevo.md`. Usar `20-diagrama-bd.md` y `30-diagrama-vista-logica.md` como ejemplo concreto.
2. **Si el usuario pregunta por la solución del ejemplo** → leer `10-enunciado-bdbol.md` + `20` + `30`.
3. **Si el usuario quiere replicar visualmente** → `60-glosario-estereotipos.md` + `70-recorrido-clic-clic-vp.md`.
4. **Si Visual Paradigm da problemas** → `80-troubleshooting-vp-mac.md`.
5. **Si necesita comprobar de dónde sale una afirmación** → `90-trazabilidad.md`.
6. **Si necesita el informe completo clic-a-clic + receta reusable** → `95-analisis-clic-a-clic-vp-afg.md`.
7. **Si va a enseñar el proceso al alumno con Codex/Computer Use** → `96-guia-alumno-computer-use-vp-afg.md`.
8. **Si necesita puntos concretos para mover el cursor por cada elemento** → `97-mapa-clics-computer-use.md`.
9. **Si necesita una sesión narrada lista para ejecutar** → `98-guion-sesion-computer-use.md`.
10. **Si Computer Use no encuentra la ventana de VP** → `99-evidencia-ui-computer-use-2026-05-22.md`.
11. **Si quiere empaquetar el método como skill reusable** → `../../skills/iweb-afg-vp-computer-use/SKILL.md`.

## Lectura mínima recomendada (≈ 10 min)

`00-overview.md` → `40-metodo-afg.md` → `60-glosario-estereotipos.md`.

Eso da el marco mental. El resto es referencia.

## Fuentes primarias vivas en este repo

- `Gestion_BDBIblio (ref-profesora).vpp` — proyecto Visual Paradigm de la profesora.
- `bd_bibloograficas_IWEB.pdf` — enunciado.
- `BD gest BDBiblio.pdf` y `vista LÓGICO Gestión TablaREfMbro.pdf` — render PDF de los dos diagramas finales.
- `visual-paradigm-all-class-diagrams-export.json` — export estructurado (clases, atributos, asociaciones, colores).
- `specs/bdbol-afg-spec.json` — verdad estructurada sintetizada por análisis previo.
- `docs/bdbol-afg-diagram-method.md` — método analítico previo (origen de gran parte del contenido).
- `skills/iweb-afg-vp-computer-use/SKILL.md` — skill local de borrador para repetir el método con Computer Use.

## Versionado

Esta KB nace en 2026-05-17. Si el método AFG cambia (la profesora introduce nuevas convenciones) la responsabilidad es:

1. Abrir un ADR nuevo en `.memory/decisions/`.
2. Actualizar `60-glosario-estereotipos.md` y `40-metodo-afg.md`.
3. Re-indexar con `fairlead index`.
