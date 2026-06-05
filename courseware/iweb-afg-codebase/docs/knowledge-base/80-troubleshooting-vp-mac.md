# 80 · Troubleshooting Visual Paradigm en macOS

> Compendio de bloqueos y comportamientos extraños observados en sesiones reales con VP 17.3 sobre macOS, especialmente cuando un agente IA (Claude Code, Codex, etc.) lo opera vía Computer Use.

## 1. Limitaciones conocidas de VP por accesibilidad

| Síntoma | Causa | Workaround |
|---|---|---|
| Click derecho no abre menú contextual | VP es una app Java sobre Swing/SWT; el bridge de accesibilidad de macOS no siempre traduce bien `right_click` programático. | Usar `Ctrl+click` o seleccionar el elemento y usar `Enter` para `Open Specification`. |
| `request_access(VP)` concedido pero clicks "caen" en el escritorio | El lienzo Java no se enfoca correctamente tras el grant. | Hacer `Cmd+Tab` para forzar foco, o un `left_click` en la barra de título antes. |
| Diálogos Specification no se ven en screenshots | VP usa pop-up modales Java que a veces no se reportan al compositor de macOS. | Hacer click en la app (barra de título) y volver a tomar screenshot tras `wait 1-2s`. |
| Selección no muestra handles | Doble click activó modo edición inline en su lugar. | `Escape` + `Escape` + click simple. |
| `cgWindowNotFound` con el proyecto abierto | WindowServer conserva una ventana de VP fuera de pantalla o en otro Space/display; AX puede ver la app pero Computer Use no tiene ventana clicable. | Recuperar la ventana con Mission Control/Dock o reabrir VP; no iniciar el guion hasta que `list_windows` marque `is_on_screen=true`. |
| `activate`, `Show All`, `Ctrl+Cmd+F` o arrastre de título no recuperan VP | La ventana Java puede estar registrada en WindowServer pero no responder como ventana macOS estándar desde el Space actual. | Parar la automatización y pedir recuperación visual manual; no hacer clics a ciegas sobre el canvas. |
| La captura completa muestra Touch ID/contraseña aunque VP aparezca en `list_windows` | macOS está bloqueado; WindowServer conserva metadatos de ventanas, pero la UI real no es clicable por el agente. | Pedir al usuario que desbloquee físicamente la sesión y repetir el gate antes de clicar. |

## 2. Vibe Island / Dynamic Island / VibeNotch

**Síntoma**: clicks programáticos en y < 130 (zona del notch superior) fallan con error:

```
Click at these coordinates would land on "Vibe Island", which is not in the allowed applications.
```

**Causa**: en MacBooks con notch (M1/M2/M3 Pro+), apps decorativas tipo VibeNotch reclaman una región alrededor del notch, que solapa la barra de menús superior y/o partes de la cinta de menús de apps.

**Workarounds**:
1. **Desactivar VibeNotch temporalmente** durante la sesión.
2. Usar **atajos de teclado** en lugar de menús (`Cmd+Shift+D` para Jump to Diagram, `Cmd+S` para guardar…).
3. Desplazar la ventana de VP **más abajo** para que los menús internos queden lejos del notch.
4. Llamar a `request_access` también para `VibeNotch` para que sus regiones no estén bloqueadas; o evitarla pidiendo a Codex que no clique en y < 130.

## 3. Doble Ollama (servicio + app) — irrelevante en VP pero confunde

Esto no afecta a VP directamente, pero suele aparecer en sesiones que combinan VP + Cognee + Ollama:

```
GGML_ASSERT([rsets->data count] == 0) failed
```

→ tienes dos `ollama serve` en el puerto 11434 (uno por homebrew, otro por la app menubar). Solución: `lsof -nP -iTCP:11434 -sTCP:LISTEN` → matar uno.

Documentado en WikiForge ADR 0006 sec. 2.3.

## 4. El `.vpp` queda marcado como modificado (`*` en la barra de título) sin haber hecho nada visible

**Causa**: un doble click en el nombre de una clase activó edición inline (aunque saliste con Escape, VP marca como modificado).

**Solución**: `Cmd+Z` varias veces. Si no, **no guardar** y cerrar sin guardar (`Cmd+W` y "Don't save").

## 5. Diálogo "Jump to: Diagram" no recibe texto al escribir

**Causa**: el input no estaba en foco aunque se vea seleccionado.

**Solución**: click directo en el input antes de escribir. Si el click es bloqueado por Vibe Island, mover el diálogo arrastrando la barra de "Jump to" hacia abajo.

## 6. Exportar PDF y los textos salen truncados

**Causa**: VP exporta lo que ve renderizado al zoom actual; a zoom bajo el motor abrevia textos largos a `consultar bd Uni Mbro...`.

**Solución**:
1. `View → Fit to Window`.
2. `View → Zoom In` 1-2 veces.
3. Esperar a que VP re-renderice (~1 s).
4. Ahora sí: `Project → Export → PDF`.

## 7. AssociationClass se separa visualmente de la asociación

Cuando mueves una clase, la línea discontinua del AssociationClass puede quedar visualmente desconectada o cruzar otra línea.

**Solución**: click derecho en la línea discontinua → `Layout → Auto Layout` o ajustar manualmente arrastrando el centro de la asociación principal.

## 8. Operación masiva "Hide Operations" no afecta a algunas clases

**Causa**: el selector `Cmd+A` selecciona shapes pero a veces VP excluye clases dentro de paquetes.

**Solución**: seleccionar paquetes también, o por clase: click derecho → `Presentation Options → Class Members → Operations → Hide All`.

## 9. Computer Use vs UI Java: cuando rendirse

Si después de 3-5 intentos un control sigue sin responder, **deja de insistir** vía Computer Use y:

1. Toma screenshots de lo que SÍ se ve.
2. Usa los exports estáticos (PDF, PNG, JSON) que ya están en el repo.
3. Para detalle estructural, consulta el **JSON export** (`visual-paradigm-all-class-diagrams-export.json`) o el **spec** (`specs/bdbol-afg-spec.json`) — son verdad estructurada sin requerir GUI.

## 10. Trucos para sesiones de inspección rápida

- **No abrir VP**: usa el JSON export + PDFs. Cubre el 95% de los casos.
- **Si necesitas abrir VP**: pídele al usuario que lo abra él y comparta screenshots. Será más rápido que automatizarlo.
- **Para reproducir diagramas a mano**: usar `iweb-afg-puml` skill → genera `.puml` → `vp-bridge import_plantuml_to_vp` → ya tienes `.vpp` sin tocar la GUI.

## 11. Versión de evaluación

VP 17.3 Evaluation Copy:
- Permite leer, modificar y exportar PDFs sin marca de agua agresiva.
- Pide registrarse cada cierto tiempo; se puede cancelar.
- Algunos export formats están limitados (XMI por ejemplo).

## 12. Logs útiles

- `~/Library/Logs/VisualParadigm/` — logs de la aplicación.
- VP guarda autosaves en `~/Documents/VPFiles/` y subdirectorios.
