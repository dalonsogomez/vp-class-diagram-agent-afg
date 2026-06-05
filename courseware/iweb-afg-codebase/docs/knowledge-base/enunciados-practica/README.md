# Enunciados prácticos resueltos estilo AFG

> 5 enunciados de Ingeniería del Software Web (4º UPSA, profesora AFG) resueltos generando el **diagrama BD** (clases persistentes), la **Vista Lógica** WAE/Conallen del proceso destacado y, cuando el enunciado lo pide, los diagramas de **actividades** y **casos de uso**.

## Índice

| # | Sistema | Tipo | Proceso destacado de la Vista Lógica | Carpeta |
|---|---|---|---|---|
| 01 | **WEB MYSPORT** | centro deportivo | Inscripción/reserva de socio en actividad | [01-mysport/](01-mysport/) |
| 02 | **ASEGURADORA MiAuto** | seguros vehículos | Contratación de nueva póliza | [02-miauto/](02-miauto/) |
| 03 | **Alquiler a un paso** | plataforma alquiler inmuebles | Alquiler de inmueble por cliente | [03-alquiler-un-paso/](03-alquiler-un-paso/) |
| 04 | **SERVIGRUA** | empresa servicios de grúas | Seguimiento de solicitud de servicio | [04-servigrua/](04-servigrua/) |
| 05 | **RRII / Erasmus** | gestión becas Erasmus UPSA | Diseño plan de convalidaciones | [05-rrii-erasmus/](05-rrii-erasmus/) |

## Estructura de cada carpeta

Cada subcarpeta contiene el análisis y los diagramas del enunciado. Los tres primeros archivos son comunes; algunos ejercicios tienen apartados adicionales.

```
NN-nombre/
├── 00-enunciado-y-analisis.md   ← resumen + Abbott + decisiones de modelado + conteos esperados
├── 01-bd.puml                   ← diagrama BD en PlantUML estilo AFG
├── 02-vista-logica.puml         ← Vista Lógica en PlantUML estilo AFG
├── 03-actividades.puml          ← si el enunciado pide diagrama de actividades
└── 03-casos-uso-cliente.puml    ← si el enunciado pide casos de uso
```

## Conteos resumen (BD)

| # | Sistema | Clases BD | Asociaciones BD | Notas |
|---|---|---|---|---|
| 01 | MySport | 9 (7 ent + 2 asoc) | 9 | `Imparte` opcional; sin él quedan 8 clases / 7 asoc |
| 02 | MiAuto | 6 | 6 | Franquicia como atributo de Poliza |
| 03 | Alquiler | 7 | 6 | 2 entidades de opinión separadas por visibilidad |
| 04 | SERVIGRUA | 12 (10 ent + 2 asoc) | ~13 | el más grande del conjunto |
| 05 | RRII Erasmus | 12 (11 ent + 1 asoc) | ~14 | Contrato 1:N Convenio |

## Convenciones aplicadas (todas las soluciones)

| Aspecto | Regla AFG aplicada |
|---|---|
| Fill class | `#7ACFF5` (rgb 122,207,245) |
| PK | `<b><back:white>` (fondo blanco, negrita) |
| FK | `<color:red>` (foreground rojo) |
| Operaciones | `hide empty members` — ocultas en BD |
| Asociaciones BD | Líneas simples sin estereotipo ni aggregation |
| Multiplicidad BD | Solo en el extremo destino (`0..*` / `1..*` / `0..1`) |
| Nota relacional al pie | `Tabla=@PK+attr+...`; asociativas `T=@pk1+@pk2` |
| Estereotipos VL | En español: `«página cte»`, `«página servidor»`, `«formulario HTML»`, `«link parameter»` |
| Relaciones VL | `«link»`, `«submit»`, `«build»` |
| Aggregations VL | `shared` (página↔formulario), `composite` (listado↔fila) |
| Link parameters | AssociationClass colgando del centro vía `(A, B) .. LP` |

## Cómo renderizar localmente

### Opción A — `plantuml` CLI (rápido)

```bash
brew install plantuml
cd "<user-home>/Developer/visual_paradigm/vp codebase/docs/knowledge-base/enunciados-practica"
for d in 0?-*/; do
  plantuml "$d"/*.puml
done
# Genera .png al lado de cada .puml
```

### Opción B — PlantUML Web Server (online, sin instalar)

Cualquier `.puml` se puede copiar a https://www.plantuml.com/plantuml/uml/ para previsualizar.

### Opción C — vp-bridge MCP (importar al .vpp de la profesora)

```
vp-bridge.render_plantuml_preview(file="01-bd.puml")
vp-bridge.import_plantuml_to_vp(file="01-bd.puml", target="/Users/.../vp codebase/Gestion_BDBIblio (ref-profesora).vpp")
```

## Cómo se ha hecho

1. Lectura de cada enunciado.
2. Análisis Abbott (sustantivos persistentes → clases BD; verbos de interacción → páginas servidor; datos de entrada → formularios; ids que viajan → link parameters).
3. Decisión de qué proceso modelar en la Vista Lógica (el destacado por la profesora al final del enunciado).
4. Diseño del BD respetando todas las reglas AFG.
5. Diseño de la Vista Lógica respetando todas las reglas AFG.
6. Documentación del razonamiento + decisiones en `00-enunciado-y-analisis.md`.

Todo basado en el **método AFG** documentado en `../40-metodo-afg.md` y la **plantilla** de `../50-plantilla-enunciado-nuevo.md`.

## Limitaciones honestas

- **Conteos sujetos a interpretación**: hay decisiones de modelado donde caben 1-2 clases más o menos según preferencia de la profesora. Lo razonable está documentado en cada `00-enunciado-y-analisis.md`.
- **`.vpp` no generado automáticamente**: he producido `.puml` (PlantUML) que se puede importar a Visual Paradigm con `vp-bridge.import_plantuml_to_vp` o desde el menú `File → Import → PlantUML…`. Generar `.vpp` directo requiere la skill `iweb-afg-vpp` con MCP `vp-class-diagram-agent` activos (no se han ejecutado en esta sesión para mantener el ritmo).
- **Diagramas de actividades y casos de uso**: se han añadido para los enunciados fotografiados que los piden expresamente; son complementarios a los class diagrams BD/VL.
- **Pesos de evaluación**: en MiAuto y otros, el examen detalla puntos por apartado. Los he respetado en `00-enunciado-y-analisis.md`.

## Vinculación con la KB

Estos 5 enunciados son ejemplos concretos del método AFG. Para entender el "por qué" de cada decisión visual y estructural:

- [40-metodo-afg.md](../40-metodo-afg.md) — receta paso a paso
- [50-plantilla-enunciado-nuevo.md](../50-plantilla-enunciado-nuevo.md) — checklist
- [60-glosario-estereotipos.md](../60-glosario-estereotipos.md) — qué estereotipo va cuándo
- [20-diagrama-bd.md](../20-diagrama-bd.md) — BD canónica de referencia (BDBOL)
- [30-diagrama-vista-logica.md](../30-diagrama-vista-logica.md) — VL canónica de referencia (BDBOL)
