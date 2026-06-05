# 40 · Método AFG — receta para resolver cualquier enunciado

> Si te dan un enunciado nuevo de IWeb / Modelado Web / Conallen / WAE en el estilo de la profesora AFG, sigue esta receta paso a paso. Sale destilada del ejemplo `BDBOL/Gestion_BDBIblio` (ver [20](20-diagrama-bd.md) y [30](30-diagrama-vista-logica.md)).

## 0. Antes de empezar

1. Lee el enunciado entero **una vez** sin marcar nada.
2. Identifica el **último apartado** del enunciado — ahí suele estar el proceso que hay que modelar en la Vista Lógica.
3. Identifica también el apartado **Modelo de Diseño → clases persistentes**; eso es el diagrama BD.

## 1. Análisis Abbott del enunciado

Marca con tres colores (mentalmente):

| Color | Qué busca | Destino |
|---|---|---|
| 🟦 Sustantivos persistentes | "factura", "usuario", "contrato", "referencia"… | Clases BD |
| 🟨 Verbos de interacción | "registrar", "consultar", "eliminar", "validar"… | Páginas servidor de la Vista Lógica |
| 🟥 Datos que el usuario introduce | "nombre", "clave", "email"… | Formularios + atributos de páginas/formularios |

Cosas a anotar aparte:
- Reglas de negocio: "una factura por mes", "numeración desde 1 cada año"…
- Cardinalidades implícitas: "cada universidad tiene sus propios miembros", "cada base contiene referencias"…
- Identificadores asignados por el sistema vs por el usuario.

## 2. Diagrama BD (clases persistentes)

### 2.1 Enumera las clases candidatas

Sustantivos persistentes → una clase cada uno. Excluye:
- Roles humanos abstractos ("administrador", "responsable") salvo que tengan datos propios.
- Conceptos derivables ("estadística", "informe", "listado").
- Atributos disfrazados ("tarifa" suele ser atributo de algo).

### 2.2 Resuelve las N:M con asociativas

Cada relación N:M con datos propios o identidad → **clase asociativa** con PK compuesta `(pk1, pk2)` siendo ambas también FK. Ejemplos del ejemplo:
- Tabla de referencias de miembros → `EntradaTabla_ref(@id_ref, @NIF_mbro)`.
- Factura ↔ Contrato → `Linea_factura(@num_fact, @id_contrato)`.

### 2.3 Asigna PK y FK

- **PK**: una por clase, fondo blanco.
- **FK**: para cada asociación, el atributo correspondiente del lado "muchos" lleva el id del lado "uno"; foreground rojo.
- **Asociativas**: ambas claves son PK + FK simultáneamente.

### 2.4 Dibuja las asociaciones

- Líneas simples sin estereotipo ni aggregation.
- Multiplicidad solo en el extremo destino (`0..*`, `1..*`, `1`).
- El origen queda sin etiqueta (`Unspecified` en VP).

### 2.5 Atributos por clase

Sólo los **estrictamente persistentes** que aparecen en el enunciado. No inventes.

Convenciones de nombre AFG:
- IDs: `id_xxx` o `NIF_xxx` o `num_xxx` según naturaleza.
- Strings: `nom_xxx`, `cod_xxx`, `email`, `user`, `clave_xxx`.
- Fechas: `fecha_xxx`, `fecha_ini`, `fecha_fin`.
- Money: `precio`, `importe`, `tarifa`.

### 2.6 Operaciones

Las **operaciones se ocultan** en la entrega PDF aunque el `.vpp` tenga get/set autogenerados. En Visual Paradigm: clic derecho en clase → `Presentation Options` → `Class Members` → desmarcar "Show Operations".

### 2.7 Nota relacional al pie

Obligatoria. En una `Note` shape de la esquina inferior izquierda. Sintaxis: `Tabla=@PK+attr+attr...`; asociativas `T=@pk1+@pk2`. Una línea por clase.

### 2.8 Colorea

- Fill de todas las clases: `rgb(122, 207, 245)`.
- PK rows: `rgb(255, 255, 255)` fondo.
- FK rows: foreground `rgb(255, 0, 0)`.

## 3. Vista Lógica (proceso destacado)

### 3.1 Elige el proceso

**Un único proceso**. El enunciado lo destaca al final (ej. "gestión completa de la tabla de referencias"). No metas varios procesos en el mismo diagrama.

### 3.2 Punto de entrada

Casi siempre hay un `Menu Entrada Xxx` (`«página cte»`) que ramifica a "existente" / "nuevo" o equivalente.

### 3.3 Login / Registro

Si el proceso empieza autenticando:

```
mbro existente ─[shared]→ intro_user_clave_mbro ─«submit»→ validar mbro
mbro nuevo     ─[shared]→ dat_mbro_nuevo        ─«submit»→ registrar mbro
```

- La página cliente **contiene** el formulario (aggregation `shared`, rombo blanco en la página).
- El formulario hace `«submit»` a la página servidor correspondiente.
- La página servidor `«build»` mensajes de error o `«link»` con `«link parameter»` para continuar.

### 3.4 Selección por enlace

Cada vez que pasas de una pantalla a otra **llevando un identificador**, crea un `«link parameter»` colgando del centro de la asociación con esos ids como atributos.

Ejemplo: tras login → consulta de la tabla del miembro:

```
validar mbro ─«link»─→ Consultar Ref Tabal Mbro
                ↓ (AssociationClass)
         ┌──────────────┐
         │ mbro selec.  │
         │ NIF_mbro     │
         │ id_uni       │
         └──────────────┘
```

### 3.5 Listados

Una página servidor `«build»` una página cliente de listado. La página cliente `[composite]` una **fila de datos** (sin estereotipo):

```
Consultar Ref Tabal Mbro ─«build»→ mostrar listado ref Tabla Mbro
                                          │ [composite]
                                          ▼
                                 datos referencia Tabla Mbro
                                   (id_ref, título, autores)
```

### 3.6 Operaciones desde el listado

Desde la página de listado o un menú de opciones, cada acción se modela:

- **Baja**: `«link»` con `«link parameter»` (id de la entidad a borrar) → página servidor que CONSULTA primero → `«build»` página de confirmación → contiene formulario → `«submit»` → página servidor que BORRA.
- **Alta**: navegación + selección por enlace + página servidor que INSERTA.
- **Modificación**: similar a baja pero con formulario de edición prellenado por la consulta.

### 3.7 Mensajes

Cada página servidor que puede fallar `«build»` una `«página cte»` de mensaje específico:
- `mensaje X incorrecto`
- `mensaje X existe`
- `mensaje_X_invalida`

### 3.8 Coherencia con el BD

Los `«link parameter»` deben tener atributos que sean **PK reales** de las clases del BD. Por eso es bueno hacer el BD primero.

## 4. Reglas inviolables

1. ❌ NUNCA mezclar pantallas en el diagrama BD.
2. ❌ NUNCA mezclar entidades persistentes en la Vista Lógica.
3. ❌ NUNCA usar aggregation en el BD.
4. ❌ NUNCA usar estereotipo en asociaciones del BD.
5. ❌ NUNCA olvidar la nota relacional al pie del BD.
6. ❌ NUNCA modelar dos procesos en una sola Vista Lógica.
7. ❌ NUNCA inventar atributos no derivables del enunciado.
8. ✅ SIEMPRE usar estereotipos en español (`«página cte»`, `«página servidor»`).
9. ✅ SIEMPRE poner multiplicidad solo en el destino del BD.
10. ✅ SIEMPRE aggregation `shared` desde la página HACIA el formulario.

## 5. Orden recomendado de trabajo

1. Lee enunciado entero.
2. Identifica proceso destacado.
3. Lista clases BD (sustantivos persistentes).
4. Resuelve N:M con asociativas.
5. Asigna PK/FK y atributos.
6. Dibuja BD con colores correctos.
7. Añade nota relacional al pie.
8. **(opcional)** valida con checklist `50-plantilla-enunciado-nuevo.md` sec. checklist BD.
9. Lista pantallas del proceso destacado.
10. Identifica formularios e inputs.
11. Identifica páginas servidor (verbos).
12. Identifica link parameters (ids que viajan).
13. Dibuja Vista Lógica con estereotipos.
14. Conecta con `«submit»`, `«build»`, `«link»`, aggregations.
15. Valida con checklist `50-plantilla-enunciado-nuevo.md` sec. checklist VL.

## 6. Tiempo estimado

| Etapa | Alumno experimentado | Primera vez |
|---|---|---|
| Lectura enunciado | 5 min | 10 min |
| BD | 30 min | 1 h |
| Vista Lógica | 1 h | 2 h |
| Pulido visual | 15 min | 30 min |
| **Total** | **~2 h** | **~4 h** |

## 7. Cuándo pedir ayuda a un agente IA

- Te has bloqueado identificando entidades vs atributos.
- Tienes dudas sobre cardinalidades.
- Te falta confianza en si una tabla intermedia debe ser asociativa o no.
- No estás seguro de qué estereotipo aplica a una página concreta.
- Quieres validar tu diagrama contra el canon de la profesora.

Para cualquiera de esos casos: **usa esta KB + skill `iweb-afg-vpp` o `iweb-afg-puml`**.
