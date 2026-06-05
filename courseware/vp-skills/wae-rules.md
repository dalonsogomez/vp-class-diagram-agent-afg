# Reglas para la Vista Lógica (WAE de Conallen)

> Estas reglas se han extraído del análisis del diagrama `vista LÓGICO Gestión TablaREfMbro` del exemplar (31 clases, 32 conectores, 5 association classes), complementadas con `Vista Lógica Registrar Usuario + Valid admin` de `AltaUsuarios.vpp`.

## V1. Qué se modela y qué NO

La Vista Lógica modela **un único proceso** de la aplicación web, mostrando cómo el usuario navega entre páginas, qué formularios envía, qué páginas servidor procesan los datos y qué páginas cliente se devuelven.

**Sí va en la Vista Lógica:**

- Páginas que el usuario ve en el navegador (estereotipo `<<página cte>>`, `<<página cliente>>` o `<<página pte>>` según la convención del corpus).
- Formularios HTML que capturan datos del usuario (`<<formulario HTML>>`).
- Páginas servidor que validan, consultan, registran o construyen respuestas (`<<página servidor>>`).
- Datos de referencia que se repiten varias veces dentro de una página cliente (clase normal sin estereotipo, asociada por agregación composite a la página).
- Parámetros que viajan en links (`<<link parameter>>` como AssociationClass).

**NO va en la Vista Lógica:**

- Tablas de la base de datos (eso es el BD).
- Clases de negocio de tipo `Cita`, `Paciente`, `Factura` (esas existen en el BD; aquí lo único que aparece es la "trayectoria" de sus identificadores).
- Procesos completos de varias funcionalidades juntas (un diagrama = un proceso).

## V2. Catálogo de estereotipos de clase

Sigue exactamente la nomenclatura del corpus. Estos son los seis estereotipos básicos:

| Estereotipo            | Cuándo usarlo                                                                                          | Atributos típicos                                |
| ---------------------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------ |
| `<<página cte>>`       | Pantalla que el usuario ve. Convención del exemplar BDBOL.                                             | Datos a mostrar (`nom_mbro`, `cod_uni`, …).      |
| `<<página cliente>>`   | Variante usada en `AltaUsuarios.vpp`. Equivalente. Elige una y usa la misma en todo el diagrama.       | Igual.                                           |
| `<<página pte>>`       | Variante específica para el rol "paciente" en HealthTrack. Úsala sólo si el contexto del rol coincide. | Igual.                                           |
| `<<formulario HTML>>`  | Formulario HTML embebido dentro de una página cliente. Captura inputs del usuario.                     | **Sólo** los campos que el usuario escribe.      |
| `<<página servidor>>`  | Acción del backend: validar, registrar, consultar, eliminar, obtener…                                  | **Ninguno** (las páginas servidor no llevan datos). |
| `<<link parameter>>`   | Parámetro que viaja en un link (id de la fila seleccionada). Va como **AssociationClass**.             | Los `id_*` del objeto seleccionado.              |
| `<<página estática>>`  | HTML puro sin lógica del servidor.                                                                     | Sin atributos.                                   |
| `<<página dinámica>>`  | Página construida por código pero sin lógica de validación.                                            | Sin atributos.                                   |
| `<<hoja estilo>>`      | CSS asociado a una página (visto en AltaUsuarios).                                                     | Sin atributos.                                   |

> **Regla de oro de los formularios**: un `<<formulario HTML>>` lleva exactamente los atributos que el usuario *introduce* en ese paso. Si en el paso 3 el usuario sólo escribe `usuario` y `clave`, el formulario tiene esos dos atributos. La fecha de nacimiento que llega más tarde NO va en este formulario; va en el siguiente.

## V3. Catálogo de estereotipos de relación

| Estereotipo  | Origen → Destino                                  | Significado                                             |
| ------------ | -------------------------------------------------- | ------------------------------------------------------- |
| `<<link>>`   | Página cliente → otra página cliente / página servidor | Hipervínculo. El usuario hace click. Puede llevar `<<link parameter>>`. |
| `<<submit>>` | Formulario HTML → Página servidor                 | Envío del formulario al servidor.                        |
| `<<build>>`  | Página servidor → Página cliente                  | El servidor "construye" la página cliente que se devuelve. |
| `<<include>>`| Página cliente → Hoja estilo / Otra página estática | Inclusión / reutilización (CSS, JS común).               |
| `<<forward>>`| Página servidor → Página servidor                 | Una página servidor delega a otra.                       |

## V4. Composición página ↔ formulario

Cuando una página cliente CONTIENE un formulario HTML, dibuja una asociación SIN estereotipo entre ambas, con **rombo blanco (aggregation SHARED, código 66)** del lado de la página y nombre del lado del formulario:

```
[<<página cte>> mbro existente] ◇—— [<<formulario HTML>> intro_user_clave_mbro]
```

En el spec:
```json
{ "from": { "class": "Cls_pagina_mbro_existente" },
  "to":   { "class": "Cls_form_login" },
  "aggregation": "shared" }
```

## V5. Composición página ↔ datos repetidos (listado)

Cuando una página cliente muestra una colección de filas (listado de elementos), modela los datos de cada fila como una clase **sin estereotipo** y conéctala a la página con **rombo negro (aggregation COMPOSITE, código 67)** y multiplicidad `1..*`:

```
[<<página cte>> mostrar listado ref Tabla Mbro] ◆—— 1..* [datos referencia Tabla Mbro
                                                          (id_ref, título, autores)]
```

En el spec:
```json
{ "from": { "class": "Cls_pagina_listado", "multiplicity": "1" },
  "to":   { "class": "Cls_dato_ref",       "multiplicity": "1..*" },
  "aggregation": "composite" }
```

> Heurística: ¿el enunciado dice «se muestra una lista de…», «por cada X se muestra…», «aparecen las referencias con su título y autor»? → es un listado. Modélalo así.

## V6. Link parameter como AssociationClass

Cuando el usuario hace click en una fila concreta de un listado, el id de esa fila viaja al servidor por la URL. Eso se modela como una **AssociationClass** con estereotipo `<<link parameter>>` colgando de la asociación `<<link>>` que va de la página al servidor:

```
[<<página cte>> listadoEspecialidad] ──<<link>>──▶ [<<página servidor>> obtenerMedico]
                                          │
                                          │ (AssociationClass)
                                          ▼
                       [<<link parameter>> Especialidad seleccionada
                                            id_Especialidad]
```

En el spec:
```json
{
  "id": "AC_especialidad_sel",
  "kind": "AssociationClass",
  "name": "Especialidad seleccionada",
  "stereotypes": ["link parameter"],
  "associated_relationship": "R_listado_to_obtenerMedico",
  "attributes": [{ "name": "id_Especialidad" }]
}
```

> Casos del exemplar: `mbro seleccionado(NIF_mbro)`, `Especialidad seleccionada(Id_Especialidad)`, `Medico asignado(Id_Medico)`, `hora seleccionada(Id_Horario)`, `ref_baja(id_ref, NIF_mbro)`.

## V7. Procedimiento de modelado paso a paso

Lee el enunciado del proceso y aplica este algoritmo, en este orden, sin saltarte pasos:

1. **Identifica el punto de entrada**: ¿qué página cliente ve el usuario primero? (típicamente `Menu <X>`, `opciones acceso pte`, `pantalla login`).
2. **Reconoce el flujo de autenticación**: si el enunciado menciona «introduce sus datos», «valida su identidad», casi siempre necesitas:
   - `<<página cte>> opciones acceso` con dos `<<link>>` a `intro login` y `intro registro`.
   - `<<formulario HTML>> intro login (user, clave)` ◇— a una `<<página cte>>`.
   - `<<formulario HTML>> intro login` ──`<<submit>>`──▶ `<<página servidor>> validar usuario`.
   - `<<página servidor>> validar usuario` ──`<<build>>`──▶ `<<página cte>> mensaje error` y `<<página cte>> menú principal` con guarda `[válido]` / `[no válido]`.
3. **Por cada acción del usuario, crea**:
   - Una `<<página cte>>` que muestra opciones (si hay selección).
   - Si el usuario rellena algo: un `<<formulario HTML>>` agregado a la página.
   - Una `<<página servidor>>` que recibe el `<<submit>>`.
   - Una `<<página cte>>` resultado, construida con `<<build>>`.
4. **Por cada selección de fila**: añade un `<<link parameter>>` como AssociationClass con los `id_*` mínimos necesarios para identificar la fila.
5. **Por cada decisión del enunciado**: añade una guarda entre corchetes en la asociación, p.ej. `[disponible]`, `[no disponible]`, `[usuario válido]`.
6. **Cierra el flujo** devolviendo al usuario al menú o mostrando un mensaje de confirmación.

## V8. Plantillas reutilizables

### Plantilla "Login + acceso"

```
[<<página cte>> opciones Acceso]
  │ <<link>> [registrado]      │ <<link>> [no registrado]
  ▼                             ▼
[<<página cte>> Validación] ◇— [<<formulario HTML>> intro login (user, clave)]
                                          │
                                          │ <<submit>>
                                          ▼
                          [<<página servidor>> validar usuario]
                                  │ <<build>> [válido]            │ <<build>> [no válido]
                                  ▼                                ▼
                            [<<página cte>> Menú]      [<<página cte>> mensaje error]
```

### Plantilla "Listado + selección + acción"

```
[<<página cte>> Menú] ──<<link>>──▶ [<<página servidor>> consultar listado]
                                              │
                                              │ <<build>>
                                              ▼
[<<página cte>> mostrar listado] ◆—— 1..* [datos fila (id_x, ...)]
                       │
                       │ <<link>>  ── (AssociationClass) ──▶ [<<link parameter>> fila sel(id_x)]
                       ▼
            [<<página servidor>> consultar detalle]
                       │
                       │ <<build>>
                       ▼
            [<<página cte>> detalle]
```

### Plantilla "Formulario de alta"

```
[<<página cte>> intro datos alta] ◇—— [<<formulario HTML>> dat_<entidad>_nuevo (campos…)]
                                              │
                                              │ <<submit>>
                                              ▼
                          [<<página servidor>> registrar <entidad>]
                                  │ <<build>> [datos correctos]   │ <<build>> [datos incorrectos]
                                  ▼                                ▼
                            [<<página cte>> mensaje éxito]   [<<página cte>> mensaje error]
```

## V9. Errores frecuentes y cómo evitarlos

| Error                                                                    | Cómo se detecta                                                                   | Cómo se corrige                                              |
| ------------------------------------------------------------------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| Modelar las tablas del BD aquí                                          | Aparecen clases con atributos persistentes y sin estereotipo de página            | Borra; eso va al BD.                                         |
| Página servidor con atributos                                            | `<<página servidor>> validar` con `user, clave`                                   | Quita los atributos; el servidor recibe vía submit.          |
| Formulario con datos de salida                                           | Formulario `mostrar resultados` con un listado de entidades                       | Eso es una página cliente con dato_ref, no un formulario.    |
| Mezclar `<<página cte>>` y `<<página cliente>>` en el mismo diagrama     | Inconsistencia de estereotipos                                                    | Decide uno y úsalo en todas.                                 |
| Olvidar el `<<build>>` y conectar página servidor → formulario           | Tipos incompatibles                                                               | Página servidor → página cliente con `<<build>>`.            |
| Link parameter como clase normal                                          | Una clase con `<<link parameter>>` aislada, sin asociarse a una asociación        | Conviértela en `AssociationClass` ligada al `<<link>>`.      |
| Múltiples procesos en el mismo diagrama                                  | Diagrama con > 50 clases o varias funcionalidades distinguibles                   | Divide en N diagramas; el enunciado pidió uno solo.          |
| Multiplicidades en `<<link parameter>>`                                  | Aparecen `1..*` o `0..*` en el AssociationClass                                   | Sin multiplicidades; un link parameter es siempre 1.         |
| Mensajes de error sin nombre concreto                                    | Cuatro `<<página cte>> mensaje error` indistinguibles                             | Nómbralos: `mensaje usuario incorrecto`, `mensaje user existe`. |

## V10. Trazabilidad obligatoria

Por cada elemento del diagrama, en el spec añade `traceability` con la frase del enunciado que lo justifica. Por ejemplo:

```json
{ "id": "Cls_form_login", "name": "intro login",
  "stereotypes": ["formulario HTML"],
  "attributes": [{"name": "user"}, {"name": "clave"}],
  "traceability": "«el usuario introduce su user y clave para validarse» (enunciado, párrafo 2)" }
```

Si una clase no se puede trazar, no la añadas: la profesora penaliza muy fuerte las clases inventadas.
