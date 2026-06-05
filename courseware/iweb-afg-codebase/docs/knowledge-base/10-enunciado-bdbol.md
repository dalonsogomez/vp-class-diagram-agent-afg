# 10 · Enunciado BDBOL — texto + análisis Abbott

> Fuente original: [`bd_bibloograficas_IWEB.pdf`](../../bd_bibloograficas_IWEB.pdf) (3 páginas, FACULTAD DE INFORMÁTICA U.P.SA., IWeb 4º).

## 1. Resumen ejecutivo (1 párrafo)

**BDBOL** (Bases de Datos Bibliográficas On Line) es una organización que gestiona bases de datos bibliográficas y las pone a disposición de la **comunidad universitaria** vía Internet. Cobra a las **universidades** por las bases que contratan; cada universidad tiene sus **miembros**, que se registran con un código que la universidad les proporciona, y pueden **consultar referencias** y mantener una **tabla personal de referencias**. Mensualmente se **facturan** los contratos.

## 2. Texto íntegro condensado por bloques (para Abbott)

### Bloque A — Organización y bases de datos
- Existe una organización (BDBOL) que **gestiona varias bases de datos** bibliográficas.
- Cada **base** tiene un **tema** distinto y **tarifa propia**.
- Las bases se ofrecen a la comunidad universitaria a través de Internet.

### Bloque B — Universidades y contratos
- Cada **universidad** contrata las bases que le interesan.
- La organización **cobra mensualmente** a cada universidad por cada una de las bases contratadas, según la **tarifa**.
- La primera vez que una universidad se da de alta se le pide **nombre, responsable/persona de contacto** y se le asigna **cuenta y clave de acceso** (para el responsable).
- Además se le proporciona **otra clave** (clave de acceso para miembros) que sirve para validar a los miembros al darse de alta.

### Bloque C — Miembros / Usuarios
- Cada universidad tiene sus propios **miembros**.
- Un miembro no es **usuario** de la organización hasta que registra sus datos: **nombre, cargo, email, universidad**.
- Internamente se le asigna **código y clave** para identificarse en accesos sucesivos.
- Al registrarse, el miembro introduce el **código de acceso** que su universidad le ha dado, para validar pertenencia.

### Bloque D — Tabla de referencias
- Un miembro registrado se crea **su propia tabla de referencias** donde guarda recursos de las bases contratadas por su universidad.
- Importante para **estadísticas** de uso.
- Puede **consultar referencias** (organizadas por base), **añadir** referencias a su tabla, **eliminar** referencias.
- Por cada referencia se muestra: **título, autor, resumen**.

### Bloque E — Facturación
- Mensualmente se factura a cada universidad por las bases contratadas.
- **Facturas numeradas a partir de uno cada año**.
- Se guarda **factura** (importe total) y sus **detalles**: a qué contratos corresponde cada línea.
- Una única factura por mes por universidad.

### Bloque F — Roles administrativos
- La **administración de la organización** mantiene actualizadas BDs y referencias, y cobra mensualmente.
- Cada **universidad** mantiene sus datos y contratos.

## 3. Apartado final del PDF (modelos pedidos)

El enunciado lista MUCHOS modelos UML pero la profesora evalúa principalmente:

> *Modelo de Diseño incluyendo el diseño de las tablas de la base de datos asociada al sistema a desarrollar.*
> - Vista lógica de clases de diseño por cada paquete o área del modelo de diseño
> - Vista de componentes de clases de diseño por cada paquete o área del modelo de diseño
> - **Diagrama de clases de diseño sólo con las clases persistentes del sistema** (clases que configuran la base de datos del sistema)
> - **Estructura (campos y claves) de cada una de las tablas que configuran la base de datos del sistema a desarrollar**

Y, en el **Modelo de Análisis**:
> *Diagrama de Secuencias detallado con clases de análisis sólo para la **gestión completa de la "tabla de referencias"** de cada miembro de la universidad que utilice los servicios de la organización.*

→ De aquí salen los dos entregables clave:
- **BD `BD gest BDBiblio`** (clases persistentes) → ver [20-diagrama-bd.md](20-diagrama-bd.md).
- **Vista Lógica `Gestión Tabla Ref Mbro`** (proceso destacado) → ver [30-diagrama-vista-logica.md](30-diagrama-vista-logica.md).

## 4. Abbott aplicado

### 4.1 Sustantivos persistentes → candidatos a clase BD

| Sustantivo del enunciado | Clase final | Justificación |
|---|---|---|
| Organización (BDBOL) | (no se modela como entidad; es el sistema mismo) | Sistema en sí. |
| Base de datos bibliográfica | `BD_Biblio` | Tema + tarifa + nombre. |
| Universidad | `Universidad` | Cliente institucional con responsable y clave para miembros. |
| Miembro / usuario | `Miembro_Uni` | Atributos personales + credenciales + pertenencia a una universidad. |
| Tabla de referencias (de cada miembro) | **No se modela como clase**; se descompone en `EntradaTabla_ref` (asociativa). | Es una relación N:M con identidad propia. |
| Recurso / referencia | `Referencia_biblio` | Pertenece a una base; tiene título, autor, resumen, tipo. |
| Contrato | `Contrato` | Une universidad y base durante un intervalo. |
| Factura | `Factura` | Número anual, importe, fecha. |
| Detalle de factura / línea | `Linea_factura` | Asociativa entre factura y contratos facturados. |
| Tarifa | atributo `precio` de `BD_Biblio` | No entidad separada; cambia poco. |
| Cuenta/clave de acceso (universidad) | atributos de `Universidad` | No entidad propia. |
| Cargo (del miembro) | atributo de `Miembro_Uni` (no aparece explícito en el spec final, simplificado). | Posible simplificación. |
| Estadísticas | no se modelan | Derivables de EntradaTabla_ref. |

### 4.2 Verbos de interacción → candidatos a página / proceso

| Verbo | Tipo de elemento WAE en la Vista Lógica |
|---|---|
| Identificar (login) | Formulario HTML `intro_user_clave_mbro` + página servidor `validar mbro` |
| Registrar miembro | Formulario HTML `dat_mbro_nuevo` + página servidor `registrar mbro` |
| Consultar tabla del miembro | Página servidor `Consultar Ref Tabal Mbro` |
| Mostrar listado de referencias | Página cte `mostrar listado ref Tabla Mbro` (+ composite `datos referencia Tabla Mbro`) |
| Eliminar referencia de la tabla | Formulario HTML `confirmar baja` + página servidor `eliminarRef Tabla` |
| Buscar bases contratadas | Página servidor `consultar bd Uni Mbro` + página cte `mostrar listado bd uni mbro` |
| Consultar referencias de una base | Página servidor `consultar ref bd uni mbro` + página cte `mostrar listado ref bd uni mbro` |
| Añadir referencia a la tabla | Página servidor `registrar ref alta tabla Ref Mbro` |
| Cobrar (facturación) | Fuera del proceso Vista Lógica; sólo BD. |
| Mantener BD/referencias (admin) | Fuera; sólo BD. |

### 4.3 Datos que viajan por enlace → link parameters

| Acción | Link parameter | Atributos |
|---|---|---|
| Tras login, llevar al consultar tabla | `mbro seleccionado` | `NIF_mbro`, `id_uni` |
| Eliminar referencia X de la tabla | `ref_baja` | `id_ref`, `NIF_mbro` |
| Listar bases de la universidad del miembro | `uni mbro` | `id_uni`, `NIF_mbro` |
| Listar referencias de la base elegida | `bd uni mbro` | `id_bd`, `NIF_mbro` |
| Añadir referencia elegida a la tabla | `ref_alta Tabla` | `id_ref`, `NIF_mbro` |

## 5. Reglas semánticas que sólo aparecen en el texto

- **Una factura por mes por universidad** → `Factura.num_fact` PK + (implícito) `id_uni` o `fecha_fact` con mes/año.
- **Numeración de factura desde 1 cada año** → PK compuesta lógica `(año, num)` pero en el modelo se simplifica como PK simple `num_fact`.
- **Código de universidad para miembros** → `Universidad.cod_uni` y el miembro lo introduce en alta (`dat_mbro_nuevo.clave_uni`).
- **Universidad responsable de vigilar** uso del código → fuera del modelo (regla de negocio externa).

## 6. Atributos que se renombran/simplifican entre enunciado y diagrama

| Enunciado | Modelo |
|---|---|
| "nombre" del miembro | `nom_bro` |
| "cargo que desempeña" | no modelado en el spec final |
| "código asignado por el sistema" | `user` (sirve de login) |
| "clave asignada por el sistema" | `clave_mbro` |
| "código que su universidad le da" | `Universidad.cod_uni` + recogido en formulario `dat_mbro_nuevo.clave_uni` |
| "tarifa" | `BD_Biblio.precio` |
| "resumen" de la referencia | `Referencia_biblio.resumen` |
| "responsable / persona de contacto" universidad | `Universidad.responsable` |

## 7. Trazabilidad enunciado → diagramas

Cada bloque del enunciado se mapea a un trozo concreto del modelo:

- Bloque A → `BD_Biblio` + asociación `BD_Biblio → Referencia_biblio (1..*)`.
- Bloque B → `Universidad`, `Contrato`, asociaciones `Universidad→Contrato (1..*)`, `BD_Biblio→Contrato (0..*)`.
- Bloque C → `Miembro_Uni`, asociación `Universidad→Miembro_Uni (0..*)`; en VL: `Menu Entrada Mbro` → `mbro existente`/`mbro nuevo` → `validar mbro`/`registrar mbro`.
- Bloque D → `EntradaTabla_ref` (asociativa entre `Miembro_Uni` y `Referencia_biblio`); en VL: `Consultar Ref Tabal Mbro`, `Menu Opc Tabla Mbros`, baja, búsqueda, alta.
- Bloque E → `Factura`, `Linea_factura`, asociaciones `Factura→Linea_factura (1..*)` y `Contrato→Linea_factura (1..*)`.
- Bloque F → no aparece como clase; son actores fuera del scope del proceso modelado.
