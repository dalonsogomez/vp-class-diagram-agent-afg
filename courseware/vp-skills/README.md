# iweb-class-diagrams · Skill para Claude

Genera diagramas de clases UML nativos en Visual Paradigm (`.vpp`) siguiendo el estilo de la profesora AFG (UPSA) para la asignatura **Ingeniería del Software Web (4º)**. Produce siempre dos diagramas:

1. **`BD <sistema>`** — Diagrama de clases / entidad-relación.
2. **`Vista Lógica <proceso>`** — Diagrama WAE (Conallen) del proceso solicitado.

## Instalación

### En Claude Cowork (proyecto)

1. Descomprime esta carpeta `iweb-class-diagrams/` en `~/.claude/skills/` (macOS/Linux) o `%USERPROFILE%\.claude\skills\` (Windows).
2. Reinicia el desktop de Claude.
3. Abre el proyecto Cowork (creado con el contenido de `COWORK_PROJECT_INSTRUCTIONS.md` pegado en el campo *Instructions*) y la skill se cargará automáticamente cuando el usuario hable de modelado UML, IWeb, Visual Paradigm o `.vpp`.

### En Claude Code

```bash
mkdir -p ~/.claude/skills/iweb-class-diagrams
cp -r SKILL.md references examples ~/.claude/skills/iweb-class-diagrams/
```

### Vía API (claude.ai · Custom Skills)

Settings → Customize → Create Skill → Upload, sube el `.zip` de esta carpeta. Aparecerá como `iweb-class-diagrams`.

## Dependencias

La skill **invoca** los servidores MCP siguientes (que ya tienes conectados):

- `vp-class-diagram-agent:*` — el plugin Java que aplica los `ClassDiagramSpec.json` a Visual Paradigm Desktop a través de la Open API.
- `vp-bridge:*` — apertura del `.vpp` resultante en VP Desktop.

Si esos MCP no están disponibles, la skill funciona igualmente y entrega los dos `ClassDiagramSpec.json` y la explicación paso-a-paso para que tú los apliques manualmente.

## Estructura

```
iweb-class-diagrams/
├── SKILL.md                                   # Entry point (frontmatter + workflow)
├── README.md                                  # Este archivo
├── references/
│   ├── style.md                               # Colores, fuentes, aggregations
│   ├── bd-rules.md                            # Reglas para el diagrama BD
│   ├── wae-rules.md                           # Reglas para la Vista Lógica
│   └── checklist.md                           # Checklist final de validación
└── examples/
    └── padel-exam-walkthrough.md              # Ejemplo trabajado completo
```

Total: 6 ficheros markdown, ~1 200 líneas, todo en español técnico.

## Conformidad con la guía oficial

| Requisito oficial                                               | Cumplimiento |
| --------------------------------------------------------------- | ------------ |
| `name` ≤ 64 caracteres, kebab-case, sin "anthropic"/"claude"    | ✓ 19 chars   |
| `description` ≤ 1024 caracteres, no XML, en tercera persona     | ✓ 951 chars  |
| `description` incluye "qué hace" + "cuándo usarla"             | ✓            |
| `description` ligeramente "pushy" (combate undertriggering)     | ✓            |
| `SKILL.md` body ≤ 500 líneas                                   | ✓ 275 líneas |
| Una sola descripción por skill                                  | ✓            |
| Referencias a un único nivel de profundidad                     | ✓            |
| Forward-slashes en paths                                        | ✓            |
| Terminología consistente                                        | ✓            |
| Workflow checklist incluido                                     | ✓            |

## Cómo desinstalar

```bash
rm -rf ~/.claude/skills/iweb-class-diagrams
```

## Versión

`v1.0.0` · Generada 2026-04-29 · Probada con `Gestion_BDBIblio__2_.vpp`, `AltaUsuarios.vpp`, `ModeladoWebHealthTrackFinal.vpp`.
