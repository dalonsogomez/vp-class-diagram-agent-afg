# 70 · Recorrido clic-a-clic en Visual Paradigm

> Qué clicar exactamente en Visual Paradigm Professional 17.3 para reproducir o auditar un diagrama estilo AFG. Las observaciones vienen de sesión real con el archivo `Gestion_BDBIblio (ref-profesora).vpp` en macOS.

## 1. Abrir el proyecto

1. **Visual Paradigm → Project → Open** → seleccionar el `.vpp`.
2. Acepta evaluation copy si aparece (la versión de evaluación funciona para inspeccionar).
3. El proyecto carga el primer Class Diagram automáticamente.

## 2. Cambiar entre diagramas

### Opción A — buscador (más rápido)
- `Cmd+Shift+D` → aparece "Jump to: Diagram".
- Escribe parte del nombre → click en el resultado o Enter.

### Opción B — Diagram Navigator
- Sidebar izquierda vertical: `Diagram Navigator` (texto rotado 90°).
- Click para desplegar.
- Árbol con todos los diagramas; doble click para abrir.

### Opción C — pestañas
- Si dos diagramas están abiertos, aparecen pestañas en la parte superior del lienzo (debajo del breadcrumb).

## 3. Inspeccionar una clase

### Click simple
- Selecciona la clase.
- Aparecen **8 handles negros** (esquinas + puntos medios).
- Side panel `Property` (sidebar izquierda) muestra propiedades básicas.

### Doble click
- En el **header** (nombre): activa **edición inline del nombre**. Cuidado, fácil cambiar el nombre por accidente.
- En el **cuerpo** (atributos / operaciones): selecciona el atributo/operación concreto.
- En el **borde** (cerca de la línea): no hace nada útil.

### Click derecho (Ctrl+click en macOS)
- Abre menú contextual: `Open Specification...`, `Presentation Options`, `Rename`, etc.
- **Limitación macOS**: en VP la respuesta a click derecho a veces es errática desde apps de automation. Si no abre, prueba `Ctrl+click`.

### Open Specification (diálogo grande)
- Atajo: seleccionar clase + `Enter` (en algunas versiones) o `Ctrl+Enter`.
- Vía menú: `Modeling → Open Specification` con la clase seleccionada.
- Muestra: General, Attributes, Operations, Relationships, Stereotypes, Tagged Values…

## 4. Inspeccionar un atributo

- Click simple en la fila del atributo → selecciona.
- Doble click → edición inline (cuidado).
- Click derecho → `Open Specification` → diálogo con tipo, multiplicidad, default, visibilidad, stereotypes, **background/foreground color** (← aquí se ve PK blanco / FK rojo).

## 5. Inspeccionar una asociación

**Punto crucial**: dónde clicas en la línea de la asociación cambia QUÉ ves.

| Dónde clicas | Qué ves |
|---|---|
| **Centro de la línea** | La asociación completa: estereotipo, dirección, AssociationClass (link parameter), nombre. |
| **Extremo cerca de una clase** | El "Association End" de ese lado: multiplicidad, rol, navegabilidad, **aggregation kind** (none / shared / composite), qualifier. |
| **Sobre la etiqueta de multiplicidad** | Editar la multiplicidad directamente. |
| **Sobre el rombo de aggregation** | Editar tipo de aggregation. |

→ Si te falta info en el extremo, **clica el centro**. Si te falta multiplicidad, **clica el extremo**.

## 6. Inspeccionar un AssociationClass (link parameter)

- Click en la **clase colgante** (no en la asociación) → selecciona el AssociationClass como entidad.
- Click en la **línea discontinua** entre la asociación principal y el AssociationClass → muestra la dependencia.
- Click en el **centro de la asociación principal** → muestra que tiene un AssociationClass adjunto.

## 7. Reproducir colores AFG

### Cambiar fill de una clase
1. Click derecho en clase → `Format... → Fill`.
2. En "Color" pulsa `Custom...` → pestaña RGB → 122, 207, 245 → OK.

### Cambiar background de un atributo (PK blanco)
1. Click derecho en atributo → `Format... → Fill`.
2. Color RGB 255, 255, 255.

### Cambiar foreground (texto) de un atributo (FK rojo)
1. Click derecho en atributo → `Format... → Font`.
2. Color RGB 255, 0, 0.

## 8. Ocultar operaciones (BD)

Por clase:
1. Click derecho en clase → `Presentation Options → Class Members → Operations → Hide All`.

Para todas las clases del diagrama:
1. Selecciona todas (`Cmd+A`).
2. Right click → `Presentation Options → Class Members → Operations → Hide All`.

## 9. Añadir la nota relacional al pie del BD

1. En la sidebar `Cursor`: encontrar `Note` (icono de nota).
2. Arrastrar al lienzo (esquina inferior izquierda).
3. Doble click → escribir el texto multilínea:
   ```
   BD_biblio=@id_bd+nom_bd+tema+precio
   Referencia=@id_ref+cod_bd+autor+tipo_ref
   ...
   ```
4. Click fuera para confirmar.

## 10. Mover y reorganizar

- Click + drag en clase → mover.
- `Cmd + arrow` → micro-ajuste.
- `Cmd+Shift+arrow` → mover en mayor distancia.
- Asociaciones siguen automáticamente; si quedan feas, click derecho en línea → `Layout → Straighten`.

## 11. Exportar PDF

1. `Project → Export → PDF`.
2. Selecciona el diagrama actual o todos.
3. Carpeta destino.
4. **Truco**: antes de exportar, `View → Fit to Window` + `View → Zoom In` un par de veces para que los textos no se trunquen.

## 12. Atajos útiles macOS

| Acción | Atajo |
|---|---|
| Jump to diagram | `Cmd+Shift+D` |
| Diagram Navigator panel | `Cmd+Shift+M` (varía por versión) |
| Open Specification | `Enter` (con elemento seleccionado) |
| Deshacer | `Cmd+Z` |
| Save | `Cmd+S` |
| Cerrar diagrama | `Cmd+W` |
| Cerrar proyecto | `Cmd+Shift+W` |
| Salir | `Cmd+Q` |

## 13. Checklist visual antes de exportar

- [ ] Todas las clases con fill azul `rgb(122, 207, 245)`.
- [ ] PK con fondo blanco visible.
- [ ] FK con texto rojo visible.
- [ ] Operaciones ocultas (en BD).
- [ ] Multiplicidades solo en destino (BD).
- [ ] Estereotipos en español (VL).
- [ ] Aggregations con el rombo en el lado correcto (VL).
- [ ] Link parameters colgando del centro de su asociación (VL).
- [ ] Nota relacional al pie (BD).
- [ ] Sin clases solapadas.
- [ ] Sin texto truncado al hacer zoom out.

## 14. Si algo no responde

Ver [80-troubleshooting-vp-mac.md](80-troubleshooting-vp-mac.md).
