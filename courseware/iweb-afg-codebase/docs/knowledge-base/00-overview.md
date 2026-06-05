# 00 · Overview

## Qué es este conocimiento

La asignatura **Ingeniería Web (4º, UPSA)** impartida por la profesora **AFG** pide modelar sistemas de información Web usando el **Proceso Unificado** con **UML adaptado por la notación WAE de Conallen**. En cualquier examen o ejercicio, **dos diagramas concentran la nota**:

1. **Diagrama de clases persistentes (BD)** — equivalente a un entidad-relación traducido a UML, con clases que representan tablas y atributos marcados como PK (fondo blanco) y FK (texto rojo).
2. **Vista Lógica de un proceso** — un diagrama de clases UML con estereotipos WAE (`«página cte»`, `«formulario HTML»`, `«página servidor»`, `«link parameter»`) que modela la navegación de un proceso concreto del enunciado.

El ejemplo canónico resuelto en clase es **BDBOL** (Bases de Datos Bibliográficas On Line): una organización que vende acceso a bases de datos bibliográficas a universidades cuyos miembros consultan referencias y mantienen su tabla personal.

## A quién sirve esta KB

- **Daniel Alonso Gómez (alumno)** que necesita resolver enunciados nuevos con el mismo estilo.
- **Cualquier agente IA** invocado por Daniel para ayudarle: Claude, Codex, Cursor, GPT-X, etc.
- **Skills concretas** que ya existen y que pueden consultar esta KB como contexto:
  - `iweb-afg-vpp` (genera `.vpp`)
  - `iweb-afg-puml` (genera `.puml`)
  - `iweb-class-diagrams` (genérica)

## Mapa mental rápido

```
┌─────────────────────────────────────────────────────────────┐
│                    ENUNCIADO AFG (3 pág.)                   │
│            Texto descriptivo + lista de modelos             │
│         + un proceso destacado al final del PDF             │
└────────────────────────┬────────────────────────────────────┘
                         │ Abbott (sustantivos / verbos)
            ┌────────────┴────────────┐
            ▼                         ▼
┌───────────────────────┐  ┌──────────────────────────┐
│  DIAGRAMA BD          │  │  VISTA LÓGICA            │
│  (clases persistentes)│  │  (proceso WAE/Conallen)  │
├───────────────────────┤  ├──────────────────────────┤
│ • Entidades           │  │ • Páginas cte            │
│ • Asociativas (N:M)   │  │ • Formularios HTML       │
│ • PK blanco / FK rojo │  │ • Páginas servidor       │
│ • Sin estereotipos    │  │ • Link parameters        │
│ • Multiplicidad uni-  │  │ • <<link>>, <<submit>>,  │
│   lateral (0..*/1..*) │  │   <<build>>              │
│ • Asociaciones simples│  │ • Aggregation shared/    │
│ • Nota relacional @PK │  │   composite              │
└───────────────────────┘  └──────────────────────────┘
            │                         │
            └────────────┬────────────┘
                         ▼
              ┌────────────────────┐
              │  ENTREGA (PDF)     │
              │  Fondo azul        │
              │  rgb(122,207,245)  │
              │  Operaciones OFF   │
              └────────────────────┘
```

## Lo único que cambia entre ejercicios

- **Dominio**: bibliotecas, hoteles, gimnasios, talleres, citas, cursos…
- **Proceso destacado**: el último apartado del enunciado siempre pide modelar un proceso concreto en la Vista Lógica.

Todo lo demás (estereotipos, colores, multiplicidades, nota al pie, agrupación de páginas) es invariante.

## Cifras del ejemplo BDBOL

Para tener una referencia de tamaño esperado:

| Diagrama | Clases | Asociaciones |
|---|---|---|
| BD `BD gest BDBiblio` | 8 persistentes (6 entidades + 2 asociativas) | 8 simples sin estereotipo |
| Vista Lógica `Gestión Tabla Ref Mbro` | 31 semánticas (36 en el export por artefactos VP) | 27 relaciones, 5 link parameters |

Cifras validables corriendo `jq` sobre `specs/bdbol-afg-spec.json` (comandos en sec. `validation` del propio spec).

## Qué NO está en esta KB

- Diagramas de casos de uso, secuencia, actividades, navegación, storyboards — el enunciado los pide pero la profesora se centra al evaluar en los dos arriba.
- Generación de código a partir de los modelos.
- Implementación real del sistema BDBOL.

## Cómo navegar

- Para empezar: `40-metodo-afg.md`.
- Para reproducir el ejemplo: `20-diagrama-bd.md` + `30-diagrama-vista-logica.md`.
- Para resolver enunciado nuevo: `50-plantilla-enunciado-nuevo.md`.
- Para problemas con VP: `80-troubleshooting-vp-mac.md`.
