# 97 · Mapa de clics para Computer Use — VP AFG

> Objetivo: convertir el export estructurado de Visual Paradigm en una ruta
> visual reproducible. El alumno puede ver el cursor pasar por cada clase,
> relación y link parameter, mientras Codex explica qué propiedad se verifica y
> por qué existe según el enunciado.

## 1. Artefactos generados

| Artefacto | Uso |
|---|---|
| `visual-paradigm-click-map-afg.json` | Mapa máquina: coordenadas, propiedades y racionales |
| `click-map-bd-gest-bdbiblio.svg` | Mapa visual del diagrama BD |
| `click-map-vista-logico-gestion-tablarefmbro.svg` | Mapa visual de la Vista Lógica |
| `scripts/generate-click-map-afg.py` | Regenera los mapas desde el export VP |

Para la narración docente completa, usar
`98-guion-sesion-computer-use.md` junto a este mapa.

Las coordenadas son del canvas exportado por Visual Paradigm, no píxeles de una
captura concreta. Si la ventana está a otro zoom o desplazada, Computer Use debe
mapear visualmente el punto al elemento visible. Si el canvas Java no devuelve
propiedades, se usa el SVG como guía visual y el JSON/export como evidencia
estructural.

## 2. Cobertura verificada

| Diagrama | Clases | Relaciones | Link parameters |
|---|---:|---:|---:|
| `BD gest BDBiblio` | 8 | 8 | 0 |
| `vista LÓGICO Gestión TablaREfMbro` | 31 | 27 | 5 |

Esto coincide con `specs/bdbol-afg-spec.json` y
`visual-paradigm-all-class-diagrams-export.json`.

## 3. Cómo usarlo con Computer Use

1. Abrir Visual Paradigm nativo y cargar `Gestion_BDBIblio`.
2. Abrir el diagrama objetivo.
3. Mantener zoom estable, preferiblemente `100%` o `Fit to Window`.
4. Leer el JSON de mapa y recorrer `classes`, `relationships` y
   `link_parameters` en orden.
5. Para cada clase:
   - mover el cursor al centro `click`;
   - clicar la caja;
   - abrir `Open Specification` si VP responde;
   - narrar nombre, estereotipo, atributos clave y motivo.
6. Para cada relación:
   - mover el cursor a `center_click`;
   - clicar el conector;
   - mover a `from_edge_click` y `to_edge_click`;
   - narrar multiplicidad, navegabilidad, aggregation y estereotipo.
7. Para cada `link parameter`:
   - clicar el rectángulo de parámetro;
   - explicar qué identificadores viajan por el enlace.

Si VP no permite abrir especificaciones mediante clic, no se debe inventar el
dato. La frase correcta es:

```text
Esto lo estoy señalando visualmente en el lienzo; la propiedad fina está
verificada en el export de Visual Paradigm y en la spec canónica.
```

## 4. Qué debe explicar Codex mientras mueve el cursor

### BD

Para cada clase:

- **Qué es**: entidad persistente o entidad asociativa.
- **Por qué existe**: frase del enunciado que la obliga.
- **Qué claves tiene**: PK fondo blanco y FK rojo.
- **Qué no debe tener**: pantallas, formularios, estereotipos WAE.

Para cada asociación:

- **Por qué conecta esas clases**: regla de negocio.
- **Qué multiplicidad se ve**: en AFG suele estar solo en el extremo destino.
- **Qué se descarta**: sin aggregation, sin estereotipo, sin navegabilidad
  relevante en BD.

### Vista Lógica

Para cada clase:

- `«página cte»`: pantalla que ve el usuario.
- `«formulario HTML»`: datos que el usuario envía.
- `«página servidor»`: lógica que valida, consulta, registra o elimina.
- Clase sin estereotipo: fila repetida de un listado.
- `«link parameter»`: ids que viajan cuando el usuario selecciona por enlace.

Para cada relación:

- `«link»`: navegación por enlace.
- `«submit»`: envío de formulario a servidor.
- `«build»`: servidor construye página de respuesta.
- `shared`: una página cliente contiene un formulario.
- `composite`: una página de listado está compuesta por filas de datos.

## 5. Validación del mapa

Regenerar:

```bash
python3 scripts/generate-click-map-afg.py
```

Validar conteos:

```bash
jq '.diagrams[] | [.name, (.classes|length), (.relationships|length), (.link_parameters|length)]' docs/knowledge-base/visual-paradigm-click-map-afg.json
```

Resultado esperado:

```text
["BD gest BDBiblio",8,8,0]
["vista LÓGICO Gestión TablaREfMbro",31,27,5]
```

## 6. Regla pedagógica

El cursor sirve para que el alumno entienda dónde está cada decisión en el
diagrama. La justificación no sale solo del clic: sale de cruzar tres evidencias:

1. enunciado;
2. forma visual en VP;
3. propiedad estructural en export/spec.

Esa separación evita el error más común: creer que una captura bonita basta para
entender por qué la profesora modeló así.
