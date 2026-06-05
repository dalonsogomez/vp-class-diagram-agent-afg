# Checklist final de validación

> Copia este bloque al final de cada respuesta y marca cada ítem `[x]` o `[ ]` según corresponda. La profesora puntúa explícitamente sobre estos puntos.

## A. Diagrama BD

```
- [ ] El nombre del diagrama empieza por "BD " (ej. "BD GestPaddle").
- [ ] Hay UNA clase por cada sustantivo persistente del enunciado, ni más ni menos.
- [ ] No hay clases inventadas (todo elemento tiene traceability con cita literal).
- [ ] Cada clase tiene EXACTAMENTE una PK simple O una PK compuesta de FKs.
- [ ] PKs marcadas con background blanco RGB(255,255,255) en VP.
- [ ] FKs marcadas con foreground rojo RGB(255,0,0) en VP.
- [ ] Atributos PK+FK llevan ambos colores.
- [ ] El relleno de cada clase es azul claro RGB(122,207,245).
- [ ] Atributos privados (-), operaciones públicas (+).
- [ ] Hay getter+setter por cada atributo persistente (luego ocultados).
- [ ] El compartimento de operaciones está oculto en la vista (Hide Operations).
- [ ] Multiplicidades sólo en {1, 0..1, 0..*, 1..*}, nunca otras.
- [ ] Cada multiplicidad coincide con la frase del enunciado citada.
- [ ] No hay rombos (aggregation = none) salvo composición textualmente justificada.
- [ ] Hay tabla asociativa en TODA M:N o evento registrable.
- [ ] No hay datos derivados persistidos (calculables al vuelo).
- [ ] No hay clases-pantalla, formularios, mensajes ni controladores.
```

## B. Diagrama Vista Lógica

```
- [ ] El nombre del diagrama empieza por "Vista Lógica " seguido del proceso.
- [ ] El diagrama cubre UN ÚNICO proceso de principio a fin.
- [ ] Hay un punto de entrada claro (página inicial del proceso).
- [ ] Hay un punto de salida claro (mensaje de confirmación o vuelta a menú).
- [ ] Estereotipos de clase consistentes (página cte / cliente / pte: elige uno).
- [ ] Cada formulario HTML lleva sólo los campos que el usuario introduce
      en ese paso (no de salida).
- [ ] Cada página servidor NO lleva atributos.
- [ ] Cada selección de fila tiene un AssociationClass <<link parameter>>
      con los id_* necesarios.
- [ ] Cada link parameter se cuelga de un <<link>>, NO de un <<submit>>.
- [ ] Asociaciones con estereotipos correctos:
      <<link>>, <<submit>>, <<build>>, <<include>>, <<forward>>.
- [ ] Página cliente ◇—— formulario HTML (aggregation shared).
- [ ] Página cliente ◆—— 1..* dato_ref (aggregation composite) en listados.
- [ ] Cada decisión del enunciado tiene una guarda entre corchetes
      (ej. [disponible], [usuario valido]).
- [ ] No hay clases del BD aquí (Cita, Paciente, …).
- [ ] No hay multiplicidades en los <<link parameter>>.
- [ ] Cada elemento tiene traceability con cita del enunciado.
```

## C. Coherencia entre ambos diagramas

```
- [ ] Los identificadores que viajan en <<link parameter>> existen como PK
      en alguna clase del BD (ej. Id_Especialidad, NIF_mbro).
- [ ] Los nombres de campo coinciden entre BD y formularios HTML
      (si BD tiene NIF_mbro, el formulario también).
- [ ] El proceso de la Vista Lógica usa al menos las clases del BD que
      el enunciado nombra (paciente, médico, cita...).
- [ ] No hay solapamiento: ninguna clase aparece en ambos diagramas.
```

## D. Entrega y formato

```
- [ ] Se entrega el .vpp resultante (no PlantUML, no XMI, no captura).
- [ ] El .vpp se ha generado con dry_run primero y execute después
      (con confirmación del usuario).
- [ ] La explicación paso a paso "cómo se construye en VP" está incluida.
- [ ] Hay sección "decisiones con baja confianza" si las hay.
- [ ] Los .vpp originales del corpus NO se han modificado.
```

## E. Cómo usar este checklist

1. Después de generar los dos specs y aplicarlos, ejecuta este checklist
   mentalmente uno por uno.
2. Marca `[x]` lo que cumples y `[ ]` lo que NO cumples.
3. Para cada `[ ]`, vuelve atrás y corrígelo antes de entregar.
4. Si alguno es genuinamente inaplicable (ej. el enunciado no tiene
   listados), márcalo como `[N/A]` y justifica brevemente.

## F. Penalizaciones típicas observadas

| Falta                                                | Penalización aproximada |
| ---------------------------------------------------- | ----------------------- |
| PK sin marcar (sin background blanco)                | -0.5 por cada una        |
| FK sin marcar (sin foreground rojo)                  | -0.25 por cada una       |
| Multiplicidad incorrecta                             | -0.5 por cada una        |
| Clase inventada sin trazabilidad                     | -1.0 por cada una        |
| Mezclar BD y Vista Lógica en un mismo diagrama       | -2.0                     |
| Olvidar la entidad asociativa en una M:N             | -1.0                     |
| Formulario con campos de salida en lugar de entrada  | -0.5 por formulario      |
| Página servidor con atributos                        | -0.5 por página          |
| Estereotipo equivocado (`<<página servidor>>` donde toca `<<página cliente>>`) | -0.5 por elemento |
