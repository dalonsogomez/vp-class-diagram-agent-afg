# Ejemplo trabajado: «Examen Modelado Web Paddle Zacarias»

> Aplicación completa de la skill al enunciado del examen tipo. Sirve como caso-test y como muestra de la salida que la profesora espera recibir.

## Enunciado original

**Diagrama de clases BD Gestión Paddle**:

> 1 Pista puede reservarse en muchas ocasiones. 1 Socio puede realizar muchas reservas. 1 Factura puede ser asociada a varias reservas. Reservas obtiene por tanto los datos de los socios, la pista, las fechas y se le asocia 1 Factura que puede acceder a esos datos.

**Vista Lógica proceso detallado de reserva y abono de factura**:

> Socio introduce sus datos para después recibir correo con identificación para posteriormente validarse con su identificador para poder seleccionar una fecha que se le muestran si están disponibles y por último se le da la opción de seguir introduciendo fechas para realizar más reservas o por otro lado generar (como paso final) una factura con todos los datos de las reservas a las que está asociada para la confirmación del abono de las mismas y validación de la reserva.

---

## Paso 1 — Análisis del enunciado

### Sustantivos persistentes

- **Pista** — «1 Pista puede reservarse en muchas ocasiones». Es una entidad con identidad propia que existe independientemente de que tenga o no reservas. → tabla del BD.
- **Socio** — «1 Socio puede realizar muchas reservas» y «Socio introduce sus datos…recibir correo con identificación». → tabla del BD.
- **Reserva** — «Reservas obtiene por tanto los datos de los socios, la pista, las fechas» — claramente un evento registrable que liga Socio + Pista + Fecha. → tabla del BD.
- **Factura** — «1 Factura puede ser asociada a varias reservas». → tabla del BD.

### Sustantivos NO persistentes (descartados)

- «correo con identificación» — es una notificación (mensaje), no una tabla.
- «datos» — es genérico, no es entidad.
- «opción de seguir», «confirmación», «validación» — son acciones del flujo, no entidades.

### Relaciones cardinales (con cita literal)

| Origen   | Destino  | Cardinalidad        | Frase del enunciado                                   |
| -------- | -------- | ------------------- | ------------------------------------------------------ |
| Socio    | Reserva  | 1 — 0..\*           | «1 Socio puede realizar muchas reservas»              |
| Pista    | Reserva  | 1 — 0..\*           | «1 Pista puede reservarse en muchas ocasiones»        |
| Factura  | Reserva  | 1 — 1..\*           | «1 Factura puede ser asociada a varias reservas»      |

> Detalle importante: «Reserva — Factura» NO es M:N. Cada reserva pertenece a UNA factura (la del socio en ese mes), y una factura puede agrupar varias reservas. Por tanto es 1:N, no se necesita asociativa.

### Eventos registrables / asociativas

- **Reserva** YA es la entidad asociativa entre `Socio` y `Pista`. Tiene atributos propios (fechas), por lo que la modelamos como clase normal con su propia PK simple `id_reserva` (es la convención más limpia y la que se observa en los exemplares HealthTrack y BDBOL).

### Proceso de la Vista Lógica

«Reserva y abono de factura»:

1. Socio (no registrado) introduce sus datos → recibe correo con identificación.
2. Socio (registrado) se valida con su identificador.
3. Socio selecciona fecha entre las disponibles.
4. Sistema decide: «¿hacer otra reserva?» o «¿generar factura final?».
5. Si genera factura: se muestran todos los datos de reservas asociadas y se confirma el abono.

---

## Paso 2 — Diagrama BD GestPaddle

### Clases

| Clase     | Atributos                                                          | Notas                       |
| --------- | ------------------------------------------------------------------ | --------------------------- |
| `Socio`   | `id_socio` (PK, blanco), `nom_socio`, `email_socio`, `clave_socio` | Independiente.              |
| `Pista`   | `id_pista` (PK, blanco), `nom_pista`, `tipo_pista`                 | Independiente.              |
| `Reserva` | `id_reserva` (PK, blanco), `id_socio` (FK, rojo), `id_pista` (FK, rojo), `id_factura` (FK, rojo), `fecha`, `hora` | Reifica el evento: el socio reserva la pista en una fecha y se asocia a una factura. |
| `Factura` | `num_fact` (PK, blanco), `fecha_emision`, `importe_total`, `estado_abono` | Independiente.              |

### Relaciones

```
Socio    1 ──── 0..*  Reserva       (Socio.id_socio  → Reserva.id_socio)
Pista    1 ──── 0..*  Reserva       (Pista.id_pista  → Reserva.id_pista)
Factura  1 ──── 1..*  Reserva       (Factura.num_fact → Reserva.id_factura)
```

> Las tres asociaciones son `aggregation = none` (sin rombo) y `navigable_to = false`. El extremo «from» queda con multiplicidad 1 implícita.

### Spec JSON resumen

```json
{
  "diagram": { "name": "BD GestPaddle", "kind": "database", "language": "es" },
  "classes": [
    { "id": "Cls_Socio", "name": "Socio", "fill_rgb": [122,207,245],
      "hide_operations": true,
      "attributes": [
        { "name": "id_socio",   "is_pk": true, "compartment_background_rgb": [255,255,255] },
        { "name": "nom_socio" },
        { "name": "email_socio" },
        { "name": "clave_socio" }
      ] },
    { "id": "Cls_Pista", "name": "Pista",
      "attributes": [
        { "name": "id_pista",  "is_pk": true, "compartment_background_rgb": [255,255,255] },
        { "name": "nom_pista" },
        { "name": "tipo_pista" }
      ] },
    { "id": "Cls_Reserva", "name": "Reserva",
      "attributes": [
        { "name": "id_reserva",  "is_pk": true, "compartment_background_rgb": [255,255,255] },
        { "name": "id_socio",    "is_fk": true, "foreground_rgb": [255,0,0] },
        { "name": "id_pista",    "is_fk": true, "foreground_rgb": [255,0,0] },
        { "name": "id_factura",  "is_fk": true, "foreground_rgb": [255,0,0] },
        { "name": "fecha" },
        { "name": "hora" }
      ] },
    { "id": "Cls_Factura", "name": "Factura",
      "attributes": [
        { "name": "num_fact", "is_pk": true, "compartment_background_rgb": [255,255,255] },
        { "name": "fecha_emision" },
        { "name": "importe_total" },
        { "name": "estado_abono" }
      ] }
  ],
  "relationships": [
    { "id": "R_Socio_Reserva",
      "from": { "class": "Cls_Socio" },
      "to":   { "class": "Cls_Reserva", "multiplicity": "0..*" },
      "aggregation": "none",
      "traceability": "«1 Socio puede realizar muchas reservas»" },
    { "id": "R_Pista_Reserva",
      "from": { "class": "Cls_Pista" },
      "to":   { "class": "Cls_Reserva", "multiplicity": "0..*" },
      "aggregation": "none",
      "traceability": "«1 Pista puede reservarse en muchas ocasiones»" },
    { "id": "R_Factura_Reserva",
      "from": { "class": "Cls_Factura" },
      "to":   { "class": "Cls_Reserva", "multiplicity": "1..*" },
      "aggregation": "none",
      "traceability": "«1 Factura puede ser asociada a varias reservas»" }
  ]
}
```

---

## Paso 3 — Diagrama Vista Lógica «Reserva y abono de factura»

### Páginas y formularios identificados

| #  | Elemento                              | Estereotipo            | Atributos                                |
| -- | ------------------------------------- | ---------------------- | ---------------------------------------- |
| 1  | `opciones acceso socio`               | `<<página cte>>`       | —                                        |
| 2  | `intro datos socio nuevo`             | `<<página cte>>`       | —                                        |
| 3  | `dat_socio_nuevo`                     | `<<formulario HTML>>`  | `nom_socio`, `email_socio`               |
| 4  | `registrar socio`                     | `<<página servidor>>`  | —                                        |
| 5  | `mensaje correo enviado`              | `<<página cte>>`       | `email_socio`                            |
| 6  | `validar socio`                       | `<<página cte>>`       | —                                        |
| 7  | `intro_id_socio`                      | `<<formulario HTML>>`  | `id_socio`, `clave_socio`                |
| 8  | `validar_acceso`                      | `<<página servidor>>`  | —                                        |
| 9  | `mensaje socio incorrecto`            | `<<página cte>>`       | —                                        |
| 10 | `Menu Socio`                          | `<<página cte>>`       | `nom_socio`                              |
| 11 | `consultar fechas disponibles`        | `<<página servidor>>`  | —                                        |
| 12 | `mostrar listado fechas`              | `<<página cte>>`       | `id_pista`                               |
| 13 | `dato fecha disponible`               | (sin estereotipo)      | `fecha`, `hora`, `id_pista`              |
| 14 | `confirmar reserva`                   | `<<formulario HTML>>`  | —                                        |
| 15 | `registrar reserva`                   | `<<página servidor>>`  | —                                        |
| 16 | `Menu Reserva`                        | `<<página cte>>`       | —                                        |
| 17 | `generar factura`                     | `<<página servidor>>`  | —                                        |
| 18 | `mostrar resumen factura`             | `<<página cte>>`       | `num_fact`, `importe_total`              |
| 19 | `dato reserva asociada`               | (sin estereotipo)      | `id_reserva`, `fecha`, `hora`, `id_pista` |
| 20 | `confirmar abono`                     | `<<formulario HTML>>`  | `metodo_pago`                            |
| 21 | `validar abono`                       | `<<página servidor>>`  | —                                        |
| 22 | `mensaje abono confirmado`            | `<<página cte>>`       | —                                        |

### AssociationClasses (link parameters)

| Nombre                | Estereotipo           | Atributos              | Sobre asociación               |
| --------------------- | --------------------- | ---------------------- | ------------------------------ |
| `socio seleccionado`  | `<<link parameter>>`  | `id_socio`             | `validar_acceso → Menu Socio`  |
| `fecha seleccionada`  | `<<link parameter>>`  | `fecha`, `id_pista`    | `mostrar listado fechas → confirmar reserva` |

### Flujo (texto)

1. `opciones acceso socio` ──`<<link>>`──▶ `intro datos socio nuevo`  *(rama: socio nuevo)*
2. `intro datos socio nuevo` ◇—— `dat_socio_nuevo`
3. `dat_socio_nuevo` ──`<<submit>>`──▶ `registrar socio`
4. `registrar socio` ──`<<build>>`──▶ `mensaje correo enviado`
5. `mensaje correo enviado` ──`<<link>>`──▶ `validar socio` *(después de recibir correo)*
6. `opciones acceso socio` ──`<<link>>`──▶ `validar socio` *(rama: socio existente)*
7. `validar socio` ◇—— `intro_id_socio`
8. `intro_id_socio` ──`<<submit>>`──▶ `validar_acceso`
9. `validar_acceso` ──`<<build>>`── `[no válido]` ──▶ `mensaje socio incorrecto`
10. `validar_acceso` ──`<<build>>`── `[válido]` ──▶ `Menu Socio`  *(con `<<link parameter>> socio seleccionado(id_socio)`)*
11. `Menu Socio` ──`<<link>>`──▶ `consultar fechas disponibles`
12. `consultar fechas disponibles` ──`<<build>>`──▶ `mostrar listado fechas` ◆—— 1..\* `dato fecha disponible`
13. `mostrar listado fechas` ──`<<link>>`──▶ `confirmar reserva` *(con `<<link parameter>> fecha seleccionada(fecha, id_pista)`)*
14. `confirmar reserva` ──`<<submit>>`──▶ `registrar reserva`
15. `registrar reserva` ──`<<build>>`──▶ `Menu Reserva`
16. `Menu Reserva` ──`<<link>>`── `[seguir reservando]` ──▶ `consultar fechas disponibles`
17. `Menu Reserva` ──`<<link>>`── `[generar factura]` ──▶ `generar factura`
18. `generar factura` ──`<<build>>`──▶ `mostrar resumen factura` ◆—— 1..\* `dato reserva asociada`
19. `mostrar resumen factura` ◇—— `confirmar abono`
20. `confirmar abono` ──`<<submit>>`──▶ `validar abono`
21. `validar abono` ──`<<build>>`──▶ `mensaje abono confirmado`

---

## Paso 4 — Cómo construirlo en Visual Paradigm (paso a paso)

### BD GestPaddle

```
1. Project → New Diagram → Class Diagram. Nombre: "BD GestPaddle".

2. Crear clase Socio:
   - Click derecho en lienzo → Add Shape → Class.
   - Nombre: "Socio".
   - Click derecho → Open Specification → Attributes:
       Add → "id_socio", visibility Private.
       Add → "nom_socio", visibility Private.
       Add → "email_socio", visibility Private.
       Add → "clave_socio", visibility Private.
   - Marcar id_socio como PK: en el diagrama, click sobre el atributo
     "id_socio" (segundo click selecciona el atributo individualmente)
     → Format → Background Color → Custom → 255, 255, 255.
   - Para cada atributo persistente añadir getter/setter:
       Open Specification → Operations → Add → "getId_socio", visibility Public.
       Add → "setId_socio", parameters (id_socio).
       (Repetir para nom_socio, email_socio, clave_socio.)
   - Click derecho en la clase → Presentation Options → Class Members
     Display Options → Hide Operations Compartment.
   - Justificación textual (BD-rules R1, R3): «1 Socio puede realizar
     muchas reservas» — los socios son entidades independientes que
     necesitan ser identificables.

3. Crear clase Pista (mismo procedimiento):
   - Atributos: id_pista (PK, fondo blanco), nom_pista, tipo_pista.
   - Justificación: «1 Pista puede reservarse en muchas ocasiones».

4. Crear clase Reserva:
   - Atributos: id_reserva (PK, fondo blanco),
                id_socio   (FK, foreground 255,0,0),
                id_pista   (FK, foreground 255,0,0),
                id_factura (FK, foreground 255,0,0),
                fecha, hora.
   - Justificación: «Reservas obtiene por tanto los datos de los socios,
     la pista, las fechas y se le asocia 1 Factura».

5. Crear clase Factura:
   - Atributos: num_fact (PK, fondo blanco), fecha_emision,
                importe_total, estado_abono.
   - Justificación: «1 Factura puede ser asociada a varias reservas».

6. Asociaciones:
   a. Socio — Reserva:
      - Coloca el cursor sobre el borde derecho de Socio. Aparece el
        Resource Catalog (icono azul con flecha).
      - Arrastra hasta Reserva. En el menú flotante elige "Association".
      - Doble click sobre el extremo del lado de Reserva → multiplicity = "0..*".
      - El lado de Socio queda en 1 (implícito).
      - Justificación: «1 Socio puede realizar muchas reservas».
   b. Pista — Reserva: igual, multiplicity 0..* lado Reserva.
      - Justificación: «1 Pista puede reservarse en muchas ocasiones».
   c. Factura — Reserva: multiplicity 1..* lado Reserva.
      - Justificación: «1 Factura puede ser asociada a varias reservas».

7. Color de relleno de las cuatro clases (azul claro del estilo):
   - Selecciona las cuatro a la vez (Ctrl+click).
   - Format → Fill Color → Custom → 122, 207, 245, transparency 0.

8. Guarda el proyecto: File → Save (Ctrl+S).
```

### Vista Lógica «Reserva y abono de factura»

```
1. Project → New Diagram → Class Diagram. Nombre: "Vista Lógica
   Reserva y abono factura".

2. Asegúrate de que los estereotipos del corpus están disponibles:
   - Window → Stereotypes → debe haber: "página cte", "formulario HTML",
     "página servidor", "link parameter", asociación "link", "submit",
     "build". Si usas Gestion_BDBIblio__2_.vpp como template, ya están.

3. Crear "opciones acceso socio" (página cte):
   - Add Shape → Class → nombre "opciones acceso socio".
   - Doble click → Stereotypes → Add → seleccionar "página cte".

4. Crear "intro datos socio nuevo" (página cte): igual.

5. Crear "dat_socio_nuevo" (formulario HTML):
   - Class con stereotype "formulario HTML".
   - Attributes: nom_socio, email_socio.
   - Justificación: «Socio introduce sus datos».

6. Conectar página cliente con formulario (aggregation shared):
   - Resource Catalog desde "intro datos socio nuevo" → "dat_socio_nuevo".
   - Elegir "Association".
   - En la asociación, doble click → tab Aggregation → seleccionar
     "Aggregation" (rombo blanco) en el extremo de la página.

7. Crear "registrar socio" (página servidor): sin atributos.

8. Conectar formulario → servidor (submit):
   - Resource Catalog "dat_socio_nuevo" → "registrar socio".
   - Elegir "Association".
   - Doble click en la asociación → Stereotypes → "submit".
   - Marcar navegabilidad: el extremo de "registrar socio" → Navigable=true.
   - Justificación: <<submit>> de form → server (WAE V3).

9. Crear "mensaje correo enviado" (página cte) con atributo email_socio.

10. Conectar servidor → página cte (build):
    - "registrar socio" → "mensaje correo enviado", asociación con
      stereotype "build".
    - Justificación: «recibir correo con identificación».

11. Repetir el patrón para todo el flujo de "validar socio":
    - "validar socio" (página cte) ◇—— "intro_id_socio" (formulario HTML
       con id_socio, clave_socio).
    - "intro_id_socio" ──submit──▶ "validar_acceso" (página servidor).
    - "validar_acceso" ──build [no válido]──▶ "mensaje socio incorrecto".
    - "validar_acceso" ──build [válido]──▶ "Menu Socio".
    - Las guardas se escriben entre corchetes en el nombre de la asociación.

12. Crear el AssociationClass "socio seleccionado" como link parameter:
    - Resource Catalog sobre la asociación link "validar_acceso → Menu Socio".
      Aparece la opción "Association Class".
    - Nombre: "socio seleccionado". Stereotype: "link parameter".
    - Atributo: id_socio.

13. Listado de fechas disponibles:
    - "Menu Socio" ──link──▶ "consultar fechas disponibles" (página servidor).
    - "consultar fechas disponibles" ──build──▶ "mostrar listado fechas".
    - Crear "dato fecha disponible" (clase normal sin estereotipo) con
      atributos fecha, hora, id_pista.
    - Conectar "mostrar listado fechas" ◆—— "dato fecha disponible"
      con multiplicidad 1..* y aggregation = composite (rombo negro).

14. Selección de fecha (link parameter):
    - "mostrar listado fechas" ──link──▶ "confirmar reserva" (formulario
      HTML, sin atributos visibles porque la fecha viaja en el link).
    - Crear AssociationClass "fecha seleccionada" como <<link parameter>>
      sobre esta asociación, con atributos fecha, id_pista.

15. Continuar con el resto del flujo siguiendo la tabla del Paso 3.

16. Guardar (Ctrl+S).
```

---

## Paso 5 — Checklist final

```
A. Diagrama BD
- [x] Nombre empieza por "BD" → "BD GestPaddle".
- [x] 4 clases (Socio, Pista, Reserva, Factura), todas justificadas.
- [x] Cada clase tiene PK simple marcada en blanco.
- [x] Reserva tiene 3 FK marcadas en rojo (id_socio, id_pista, id_factura).
- [x] Relleno azul claro RGB(122,207,245) en las 4 clases.
- [x] Atributos privados, getters/setters incluidos y ocultos.
- [x] Multiplicidades sólo 1, 0..*, 1..*. Coinciden con citas.
- [x] No hay rombos (aggregation=none).
- [N/A] Tabla asociativa: Reserva ya reifica el evento, no hace falta otra.
- [x] No hay datos derivados.
- [x] No hay clases-pantalla.

B. Diagrama Vista Lógica
- [x] Nombre empieza por "Vista Lógica" → cubre el proceso completo.
- [x] Punto de entrada (opciones acceso socio) y de salida (mensaje
      abono confirmado) claros.
- [x] Estereotipos consistentes (todos "página cte").
- [x] Formularios sólo con campos de entrada del paso correspondiente.
- [x] Páginas servidor sin atributos.
- [x] 2 link parameters como AssociationClass: socio seleccionado,
      fecha seleccionada.
- [x] Estereotipos de relación correctos: link, submit, build.
- [x] Aggregation shared página↔formulario, composite página↔dato_ref.
- [x] Guardas [válido] / [no válido] / [seguir reservando] / [generar
      factura] presentes en las decisiones.
- [x] No hay clases del BD aquí.

C. Coherencia
- [x] id_socio, id_pista, fecha aparecen como PK/atributo en el BD y
      como link parameter en la Vista Lógica.
- [x] Nombres de campo coinciden (id_socio en BD = id_socio en formulario).
- [x] El proceso usa Socio, Reserva, Factura del BD.
- [x] No hay solapamiento.

D. Entrega
- [x] .vpp generado con dry_run + execute.
- [x] Explicación paso a paso incluida.
- [x] Decisiones inferidas listadas debajo.
- [x] Corpus original intacto.
```

---

## Decisiones inferidas con baja confianza

1. **`id_reserva` como PK simple** vs. PK compuesta `(id_socio, id_pista, fecha, hora)`. El enunciado no lo especifica. Decidí PK simple por consistencia con el patrón observado en el corpus para entidades-evento con atributos propios. Si el examen quiere PK compuesta, basta con eliminar `id_reserva` y marcar las cuatro como PK+FK.

2. **`metodo_pago` en `confirmar abono`**. El enunciado sólo dice «confirmación del abono»; añadí un campo razonable. Si el ejercicio prefiere un único botón sin datos, el formulario `confirmar abono` queda vacío y el `<<submit>>` simplemente dispara `validar abono`.

3. **Rama de socio nuevo vs. socio existente** en la Vista Lógica. El enunciado describe el flujo completo desde alta, por lo que incluí ambas ramas. Si el ejercicio sólo quiere modelar al socio existente, eliminar las clases `intro datos socio nuevo`, `dat_socio_nuevo`, `registrar socio` y `mensaje correo enviado`.
