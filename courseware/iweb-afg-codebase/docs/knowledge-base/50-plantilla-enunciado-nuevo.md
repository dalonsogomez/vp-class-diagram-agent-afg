# 50 · Plantilla para resolver un enunciado nuevo

> Copia este archivo a un sitio nuevo, rellena cada sección y ya tienes la mitad del trabajo hecho. Acompáñalo con [40-metodo-afg.md](40-metodo-afg.md) como guía.

---

## A · Encabezado del problema

- **Sistema (nombre corto)**: `<nombre>`
- **Sistema (nombre largo)**: `<descripción>`
- **Fuente enunciado**: `<archivo.pdf>`
- **Fecha de resolución**: `YYYY-MM-DD`

## B · Resumen ejecutivo (1 párrafo)

`<2-3 líneas resumiendo qué hace el sistema y quiénes son los actores principales>`

## C · Bloques del enunciado (Abbott)

Divide el enunciado en 4-6 bloques temáticos. Para cada uno, identifica:

### Bloque 1 — `<título>`
- Sustantivos persistentes: `<lista>`
- Verbos clave: `<lista>`
- Reglas de negocio: `<lista>`

(Repite para cada bloque)

## D · Apartado final del enunciado

Cita literal del proceso o procesos que el enunciado destaca para modelar:

```
<texto del último apartado>
```

→ **Proceso a modelar en Vista Lógica**: `<nombre del proceso>`

---

## E · Diagrama BD

### E.1 Clases candidatas y descarte

| Sustantivo | Decisión | Razón |
|---|---|---|
| `<sust>` | Clase / Atributo / Descartado | `<razón>` |

### E.2 Clases persistentes finales

| Clase | Tipo | Atributos | PK | FKs |
|---|---|---|---|---|
| `<clase>` | entidad / asociativa | `<lista>` | `<pk>` | `<fks>` |

### E.3 Asociaciones

| # | Origen | Destino | Multiplicidad destino | Lectura |
|---|---|---|---|---|
| 1 | | | `0..*` / `1..*` | |

### E.4 Nota relacional al pie

```
Clase1=@pk+attr1+attr2
Clase2=@pk+attr1
Asociativa=@pk1+@pk2
```

### E.5 Checklist BD

- [ ] Todas las clases son persistentes (nada de pantallas).
- [ ] Cada clase tiene PK explícita en fondo blanco.
- [ ] Las FK están en foreground rojo.
- [ ] Asociativas tienen ambas claves como PK + FK.
- [ ] Multiplicidad solo en el extremo destino.
- [ ] Asociaciones sin estereotipo ni aggregation.
- [ ] Operaciones ocultas en el PDF final.
- [ ] Fill azul `rgb(122, 207, 245)` aplicado a todas las clases.
- [ ] Nota relacional al pie con una línea por clase.
- [ ] Conteo de asociaciones ≈ conteo de clases (regla de pulgar para BDs medianas).

---

## F · Vista Lógica del proceso `<nombre>`

### F.1 Pantallas (páginas cte) identificadas

| Pantalla | Atributos visibles | Función |
|---|---|---|
| `Menu Entrada Xxx` | — | Punto de entrada |
| `mostrar listado <X>` | `<attrs>` | Listado |
| `mensaje <X> incorrecto` | — | Mensaje de error |

### F.2 Formularios HTML

| Formulario | Atributos (campos) | Contenido por | Submit a |
|---|---|---|---|
| `intro_<X>` | `<inputs>` | `<página cte>` (shared) | `<página servidor>` |

### F.3 Páginas servidor

| Servidor | Verbo del enunciado | Construye (`«build»`) | Enlaza con (`«link»`) |
|---|---|---|---|
| `validar <X>` | "identificar" | `mensaje X incorrecto` | `Consultar X` |

### F.4 Filas de datos (composite)

| Datos | Atributos | Compuesta por |
|---|---|---|
| `datos <X>` | `<attrs>` | `mostrar listado <X>` |

### F.5 Link parameters

| Link parameter | Atributos | Sobre asociación |
|---|---|---|
| `<param>` | `<ids>` | `<origen>` → `<destino>` |

### F.6 Flujo (ASCII)

```
Menu Entrada Xxx
   ├─«link»→ ...
   │
   └─«link»→ ...
```

### F.7 Checklist Vista Lógica

- [ ] Es un único proceso (el destacado en el enunciado).
- [ ] Toda página cliente con inputs tiene un `«formulario HTML»` aggregado con `shared`.
- [ ] Todo formulario hace `«submit»` a una `«página servidor»`.
- [ ] Toda página servidor `«build»` al menos una página cliente.
- [ ] Cada navegación con id lleva su `«link parameter»` colgando del centro.
- [ ] Cada listado compone `[composite]` su clase de datos repetida.
- [ ] Estereotipos en español con tildes (`«página cte»`, `«página servidor»`, `«formulario HTML»`, `«link parameter»`).
- [ ] Relaciones con estereotipo: `«submit»`, `«build»`, `«link»`.
- [ ] Mensajes de error como `«página cte»` independiente.
- [ ] Fill azul consistente con la BD.

---

## G · Validación cruzada BD ↔ VL

| Validación | OK? |
|---|---|
| Los atributos de los `«link parameter»` existen como PK de alguna clase BD | |
| Los formularios pegan inputs que se mapean a atributos del BD | |
| Las páginas servidor que listan, consultan tablas que están en el BD | |
| Ningún concepto persistente "queda colgado" sin clase BD que lo soporte | |

---

## H · Notas de entrega

- **PDF BD**: exportar `BD <nombre>` como PDF.
- **PDF Vista Lógica**: exportar `vista LÓGICO <proceso>` como PDF.
- **Cuidado con el zoom**: VP a veces corta texto si el zoom es bajo en el momento del export.

---

## I · Referencias

- Método: [40-metodo-afg.md](40-metodo-afg.md)
- Ejemplo BD: [20-diagrama-bd.md](20-diagrama-bd.md)
- Ejemplo VL: [30-diagrama-vista-logica.md](30-diagrama-vista-logica.md)
- Glosario: [60-glosario-estereotipos.md](60-glosario-estereotipos.md)
- Visual Paradigm: [70-recorrido-clic-clic-vp.md](70-recorrido-clic-clic-vp.md)
