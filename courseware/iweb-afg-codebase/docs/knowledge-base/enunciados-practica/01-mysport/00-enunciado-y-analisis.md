# 01 · WEB MYSPORT — Centro deportivo

> Fuente: enunciado entregado por Daniel, ejercicio práctico para reproducir el estilo AFG (Ingeniería del Software Web, 4º UPSA).

## 1. Resumen ejecutivo

Centro deportivo que gestiona vía web:
- **Salas** identificadas (número, capacidad).
- **Entrenadores** que imparten **actividades**; se guarda CV para asignar adecuadamente.
- **Calendario semanal anual** de actividades (por día → horario, sala, entrenador).
- **Socios** que se inscriben en actividades concretas; pagan **recibos mensuales** según **tarifa** por tipo de usuario.
- **Inscripción**: validación, búsqueda con filtros (fecha/actividad), confirmación.

## 2. Apartados pedidos por la profesora

| Apartado | Puntos | Entregable |
|---|---|---|
| Diagrama de clases o entidad relación | **3,5** | **BD del sistema** ← se modela aquí |
| Diagrama de actividades | 3,0 | **Actividades** del proceso de inscripción/reserva |
| Vista lógica | **3,5** | **VL del proceso "inscripción/reserva de socio en actividad concreta"** ← se modela aquí |

## 3. Análisis Abbott

### 3.1 Sustantivos persistentes → clases BD

| Sustantivo | Decisión | Razón |
|---|---|---|
| Centro deportivo | sistema (no clase) | Es el sistema mismo |
| Sala | `Sala` | número + capacidad |
| Entrenador / Profesor | `Entrenador` | NIF, nombre, teléfono, CV |
| Actividad | `Actividad` | nombre, descripción |
| Responsable del gimnasio | actor externo (no clase) | Mantiene datos, no es entidad |
| Tarifa (mensual por tipo usuario) | `Tarifa` | tipo, precio_mes |
| Tipo de usuario | atributo de `Tarifa` (estudiante, jubilado, otros) | Discriminador |
| Calendario semanal | `ClaseProgramada` | Clase concreta en un día/hora con sala y entrenador |
| Socio / Usuario | `Socio` | NIF, nombre, datos personales, credenciales, cuenta bancaria |
| Recibo mensual | `Recibo` | número, mes, importe |
| Inscripción / Reserva | `Inscripcion` (asociativa) | socio + clase + fecha |
| Capacidad (de sala / actividad) | atributo de `Sala` | — |
| Calendario semanal anual | concepto agregador, materializado en `ClaseProgramada` | — |

### 3.2 Decisión clave: `ClaseProgramada` vs `Imparte` N:M

El enunciado dice "asignarles las actividades más adecuadas a su experiencia". Eso sugiere conocer qué entrenadores pueden impartir qué actividades. Dos opciones:

- **A**: modelar `Imparte(NIF_ent, cod_actividad)` como asociativa → se sabe quién puede impartir qué.
- **B**: solo `ClaseProgramada` (cada clase tiene un entrenador asignado en concreto) y la "experiencia" se infiere del CV.

→ Optamos por **A** (más rigor) → 9 clases. Si la profesora prefiere B, se elimina `Imparte` y quedan 8.

### 3.3 Verbos → páginas Vista Lógica

| Verbo del enunciado | Página VL |
|---|---|
| Validarse (login) | `validar socio` (servidor) |
| Hacerse socio (registro) | `registrar socio` (servidor) |
| Seleccionar fecha/actividad | `intro filtros` (form) + `consultar horario filtrado` (servidor) |
| Mostrar horario del día | `mostrar horario actividades` (cte) |
| Seleccionar clase | link parameter sobre asociación |
| Comprobar disponibilidad | `comprobar plaza` (servidor) |
| Registrar inscripción | `registrar inscripcion` (servidor) |
| Confirmar por correo | implícito en `mostrar confirmacion` (cte) |

### 3.4 Datos que viajan por enlace → link parameters

| Acción | Link parameter | Atributos |
|---|---|---|
| Tras login → menú socio | `socio seleccionado` | `NIF_socio` |
| Aplicar filtros al listado | `filtros aplicados` | `fecha`, `cod_actividad` |
| Inscribirse en clase concreta | `clase seleccionada` | `id_clase`, `NIF_socio` |

## 4. Conteo esperado

| Diagrama | Clases | Asociaciones |
|---|---|---|
| BD | **9** (7 entidades + 2 asociativas) | **9** |
| VL | ~22 semánticas | ~18 relaciones |

## 5. Archivos

- [01-bd.puml](01-bd.puml) — diagrama BD en PlantUML.
- [02-vista-logica.puml](02-vista-logica.puml) — Vista Lógica en PlantUML.
- [03-actividades.puml](03-actividades.puml) — diagrama de actividades del proceso.

## 6. Cómo renderizar localmente

```bash
brew install plantuml
plantuml 01-bd.puml         # genera 01-bd.png
plantuml 02-vista-logica.puml
```

## 7. Cómo importar a Visual Paradigm

Vía MCP `vp-bridge`:
```
vp-bridge.import_plantuml_to_vp(file="01-bd.puml", target=".vpp existente")
```
o desde VP: `File → Import → PlantUML...`.
