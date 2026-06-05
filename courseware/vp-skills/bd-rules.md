# Reglas para el Diagrama de Clases BD (Entidad-Relación)

> Estas reglas se han extraído del análisis del diagrama `BD gest BDBiblio` del exemplar `Gestion_BDBIblio__2_.vpp`. Cada regla cita el caso del exemplar que la justifica.

## R1. Sólo clases persistentes

El BD modela tablas que tienen que existir en la base de datos del sistema. Reglas de descarte:

- **No** son clases del BD: pantallas, formularios, controladores, mensajes, listados, vistas, reportes, sesiones, notificaciones puntuales, recordatorios, mensajes de error.
- **Sí** son clases del BD: entidades del dominio (`Universidad`, `BD_Biblio`), entidades dependientes (`Contrato`, `Factura`), eventos registrables (`Linea_factura`), y relaciones M:N reificadas (`EntradaTabla_ref`).

Heurística práctica: si el enunciado dice «el sistema guarda…», «se registra…», «se almacena información sobre…» → es clase del BD. Si dice «el sistema muestra…», «se envía…», «se visualiza…» → NO es clase del BD.

> **Ejemplo de lo que no se modela**: el HealthTrack original tenía una clase `Recordatorio` que el equipo eliminó porque «ahora se generan automáticamente en vez de necesitar una clase». Aplica el mismo criterio: un recordatorio o una notificación puntual no es una tabla.

## R2. Atributos de cada clase

Cada clase tiene **al menos un atributo identificador** (PK) y todos los atributos descriptivos que el enunciado nombra. Patrón observado en el exemplar:

| Clase                | Atributos                                                                  |
| -------------------- | -------------------------------------------------------------------------- |
| `BD_Biblio`          | `id_bd` (PK), `nom_bd`, `precio`, `tema`                                   |
| `Universidad`        | `id_uni` (PK), `cod_uni`, `responsable`                                    |
| `Miembro_Uni`        | `NIF_mbro` (PK+FK), `id_uni` (FK), `nom_bro`, `clave_mbro`, `user`, `email` |
| `Contrato`           | `id_uni` (FK), `id_bd` (FK), `fecha_ini`, `fecha_fin` (PK compuesta)       |
| `Referencia_biblio`  | `id_ref` (PK+FK), `id_bd` (FK), `título_ref`, `autor_ref`, `tipo_ref`, `resumen` |
| `Factura`            | `num_fact` (PK), `importe`                                                  |
| `Linea_factura`      | `num_fact` (FK), `id_contrato` (FK) (PK compuesta)                          |
| `EntradaTabla_ref`   | `id_ref` (FK), `NIF_mbro` (FK) (PK compuesta)                               |

Conclusiones:

- **Sustantivos del enunciado se vuelven atributos** sólo si el enunciado los nombra explícitamente o son obviamente necesarios para identificar la entidad (`id_*`, `cod_*`, `num_*`).
- **No persistas datos derivados**. Ej.: `plazas_libres = total - ocupadas` → no se guarda; se calcula al consultar. Si el exemplar dice `precio` para `BD_Biblio` es porque el enunciado lo dice; no añadas `descuento` por tu cuenta.
- **No persistas datos transportados sin valor**. Si en el enunciado un usuario "introduce el código de la universidad para validarse", ese código pertenece a `Universidad.cod_uni` (donde lo valida el sistema), no a una columna nueva en `Miembro_Uni`.

## R3. Claves primarias (PK)

- Cada clase **fuerte** (independiente) tiene una PK simple, normalmente `id_<nombre>` con el formato del exemplar (`id_bd`, `id_uni`, `NIF_mbro`, `num_fact`).
- Marca la PK con **background blanco** RGB(255,255,255) en el spec:
  ```json
  { "name": "id_bd", "is_pk": true,
    "compartment_background_rgb": [255, 255, 255] }
  ```

## R4. Claves foráneas (FK) y subordinación

Toda asociación 1:N en el modelo conceptual se traduce a una **FK** en la clase del lado «N» (la del lado «muchos»). Reglas concretas observadas:

- **Universidad 1 — 0..\* Miembro_Uni** → `Miembro_Uni.id_uni` es FK (foreground rojo).
- **BD_Biblio 1 — 1..\* Referencia_biblio** → `Referencia_biblio.id_bd` es FK.

Marca la FK con **foreground rojo** RGB(255,0,0):
```json
{ "name": "id_uni", "is_fk": true, "foreground_rgb": [255, 0, 0] }
```

## R5. Subentidades (PK = FK)

Cuando una clase **no existe** sin la otra (subordinación fuerte), la PK de la subordinada es a la vez FK de la padre. En el exemplar:

- `Miembro_Uni.NIF_mbro` es PK **y** FK hacia `Universidad`.
- `Referencia_biblio.id_ref` es PK **y** FK hacia `BD_Biblio`.

Estos atributos llevan **ambos colores**: background blanco + foreground rojo.

> Heurística: si el enunciado dice «cada referencia bibliográfica pertenece a una y sólo una base de datos» y no tiene sentido tener una referencia sin BD, entonces aplica este patrón.

## R6. Tablas asociativas (M:N → entidad asociativa)

Una relación **muchos-a-muchos** o un **evento que el sistema registra** se reifica como una clase con **PK compuesta de FKs**. Casos del exemplar:

- `EntradaTabla_ref(id_ref FK, NIF_mbro FK)` ← cada miembro guarda muchas referencias en su tabla, y cada referencia puede aparecer en varias tablas de miembros.
- `Linea_factura(num_fact FK, id_contrato FK)` ← cada factura cobra varios contratos, y un contrato se cobra en varias facturas mensuales.

Reglas:

1. La clase asociativa **NO tiene** una PK propia tipo `id_*`; su PK es la composición de FKs.
2. Cada FK lleva foreground rojo. NO llevan background blanco (porque la PK es compuesta y se interpreta a nivel de clase, no de atributo).
3. Si el enunciado nombra la entidad asociativa («tabla de referencias», «línea de factura»), respeta su nombre. Si no, nombra como `<Padre1><Padre2>` o `Linea_<Padre>`.

## R7. Multiplicidades

Sólo cuatro valores válidos en este estilo:

| Lectura del enunciado                                | Multiplicidad |
| ---------------------------------------------------- | ------------- |
| «exactamente una», «una y solo una»                  | `1`           |
| «opcionalmente una», «como mucho una»                | `0..1`        |
| «cero o más», «puede tener varios» / «ninguno»       | `0..*`        |
| «al menos uno y como mucho varios»                   | `1..*`        |

> El extremo «from» en el spec del exemplar no lleva multiplicidad explícita (queda en `1` por defecto). Sólo el extremo «to» la lleva. Mantén ese patrón.

Multiplicidades comunes que se ven en el exemplar:

- `Universidad 1 — 1..* Contrato` (cada universidad firma al menos un contrato).
- `BD_Biblio 1 — 0..* Contrato` (puede haber bases sin contratos firmados).
- `BD_Biblio 1 — 1..* Referencia_biblio` (toda BD tiene al menos una referencia).
- `Universidad 1 — 0..* Miembro_Uni` (puede haber universidades sin miembros aún).
- `Factura 1 — 1..* Linea_factura` (toda factura tiene al menos una línea).
- `Contrato 1 — 1..* Linea_factura` (todo contrato se factura al menos una vez).
- `Referencia_biblio 1 — 0..* EntradaTabla_ref` (una ref puede no estar en ninguna tabla de miembro).
- `Miembro_Uni 1 — 0..* EntradaTabla_ref` (un miembro puede tener tabla vacía).

## R8. Aggregation kind (rombos) en BD

En el BD del exemplar **todas las asociaciones tienen aggregation = NONE (65)**. No uses rombos en el BD salvo que el enunciado claramente diga «el conjunto de X forma parte indivisible de Y» (composición real), lo que es muy raro en este tipo de ejercicios.

En el spec → `aggregation: "none"`.

## R9. Operaciones (getters / setters)

- Cada atributo persistente lleva sus dos operaciones: `get<NombreCamelCase>` y `set<NombreCamelCase>(<atributo>)` con visibilidad pública.
- En la VISTA del diagrama, **el compartimento de operaciones se oculta** ("Hide Operations") para que el diagrama final sea limpio.
- Si el enunciado pide operaciones de negocio explícitamente (`consultar_BDUniMbro(cod_bd)`), añádelas también — el exemplar las tiene en `BD_Biblio`.

## R10. Notas y trazabilidad

- El exemplar tiene UNA nota grande con el resumen `Tabla = @clave_primaria + atributos + @clave_foranea` para dejar trazabilidad textual de las claves.
- Recomendación: añade esa nota como `Note` en el diagrama final (el plugin lo soporta), pero los colores ya transmiten la información.

## R11. Lo que NUNCA va en el BD

- Pantallas, formularios, listados, mensajes, páginas, controladores.
- Métodos de "validar login", "enviar email", etc. (esos pertenecen a páginas servidor de la Vista Lógica).
- Atributos como "estado de la sesión", "token JWT", "fecha de último acceso" si el enunciado no los pide.
- Clases de tipo `Sistema`, `Aplicación`, `Gestor`. El sistema completo no es una clase.
- Recordatorios, notificaciones, alertas (a no ser que el enunciado pida explícitamente que se persistan, p.ej. «el sistema guarda un historial de notificaciones enviadas»).

## Plantilla de razonamiento para el BD

Por cada sustantivo persistente del enunciado, responde estas tres preguntas y deja el resultado en el campo `traceability` del spec:

1. ¿Por qué es una clase del BD? — Cita la frase exacta.
2. ¿Cuál es su PK? — Justifica por qué ese atributo identifica unívocamente.
3. ¿Con qué otras clases se relaciona y con qué multiplicidad? — Cita la frase del enunciado que lo justifique.

Si no puedes responder las tres con citas literales, no incluyas la clase.
