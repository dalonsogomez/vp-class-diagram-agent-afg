# 96 · Guía breve para alumno — Computer Use en Visual Paradigm

> Objetivo: que el alumno vea cómo se audita y reproduce el ejemplo AFG en
> Visual Paradigm usando Codex + Computer Use como cursor visible, sin depender
> solo de capturas estáticas ni de lectura interna del `.vpp`.

## 0. Por qué usar Computer Use aquí

La guía oficial de OpenAI describe Computer Use como una forma de operar
software por interfaz: el modelo inspecciona capturas, decide acciones de ratón
o teclado y vuelve a mirar qué ha cambiado. En este caso se usa para enseñar el
recorrido visual de Visual Paradigm, mientras las propiedades finas se
contrastan con export/spec para no inventar datos cuando la UI Java no los
expone de forma fiable.

## 1. Preparación

Antes de empezar:

- Abrir Codex con el complemento Computer Use instalado.
- Conceder permisos macOS de Screen Recording y Accessibility a Codex.
- Mantener la sesión macOS desbloqueada: Computer Use puede listar ventanas
  antiguas, pero no puede clicar Visual Paradigm si aparece la pantalla de
  bloqueo de Touch ID/contraseña.
- Cerrar o apartar ventanas sensibles: Codex verá la ventana que se le permita
  usar.
- Abrir Visual Paradigm Professional 17.3.
- Trabajar sobre una copia o sobre el proyecto de referencia en modo lectura;
  no modificar los `.vpp` originales.

Prompt recomendado:

```text
@Computadora abre Visual Paradigm y usa el proyecto Gestion_BDBIblio.
Quiero que recorras visualmente el diagrama BD gest BDBiblio y la vista LÓGICO
Gestión TablaREfMbro. Señala con el cursor cada clase y cada asociación,
explica qué se comprueba y justifica por qué está modelado así según el
enunciado. No modifiques el proyecto.
```

## 2. Recorrido visual del diagrama BD

El objetivo del BD es comprobar qué datos persisten.

| Acción visible | Qué debe mirar el alumno | Por qué se hace |
|---|---|---|
| Clicar `BD gest BDBiblio` en la galería de diagramas | Se abre el esquema de 8 clases azules | Es el modelo persistente, no la navegación web |
| Señalar `BD_Biblio` | PK `id_bd`, atributos `nom_bd`, `precio`, `tema` | Sale de las bases bibliográficas con tema y tarifa |
| Señalar `Universidad` | PK `id_uni`, código, nombre, responsable | Es el cliente que contrata bases |
| Señalar `Miembro_Uni` | PK `NIF_mbro`, FK `id_uni`, usuario y clave | Cada miembro pertenece a una universidad y accede al sistema |
| Señalar `Contrato` | PK propia y FKs a universidad y base | Materializa la contratación de una BD por una universidad |
| Señalar `Referencia_biblio` | FK `id_bd` | Cada referencia pertenece a una base bibliográfica |
| Señalar `EntradaTabla_ref` | PK compuesta `id_ref + NIF_mbro` | Representa la tabla personal de referencias del miembro |
| Señalar `Factura` y `Linea_factura` | Cabecera y línea de facturación | La facturación mensual se calcula sobre contratos |

Después, el cursor debe recorrer las asociaciones:

- `Universidad -> Miembro_Uni`: una universidad tiene muchos miembros.
- `Universidad -> Contrato`: una universidad puede tener muchos contratos.
- `BD_Biblio -> Contrato`: una base aparece en muchos contratos.
- `BD_Biblio -> Referencia_biblio`: una base contiene muchas referencias.
- `Miembro_Uni -> EntradaTabla_ref`: un miembro guarda muchas entradas.
- `Referencia_biblio -> EntradaTabla_ref`: una referencia puede estar en muchas tablas.
- `Factura -> Linea_factura`: una factura agrupa líneas.
- `Contrato -> Linea_factura`: cada línea factura un contrato.

Regla que el alumno debe retener: en BD no se modelan pantallas ni botones. Si
algo no debe guardarse como dato estable, no va en este diagrama.

## 3. Recorrido visual de la Vista Lógica

La Vista Lógica explica un proceso web concreto: gestión de la tabla de
referencias de un miembro.

| Acción visible | Qué debe mirar el alumno | Por qué se hace |
|---|---|---|
| Clicar `vista LÓGICO Gestión TablaREfMbro` | Aparecen páginas, formularios, servidores y parámetros | Este diagrama no es BD: es flujo web WAE |
| Señalar `Menu Entrada Mbro` | Página cliente inicial | El usuario elige entrar como miembro existente o nuevo |
| Señalar `intro_user_clave_mbro` | Formulario HTML dentro de página cliente | Los datos viajan por `submit` hacia el servidor |
| Señalar `validar mbro` | Página servidor | Comprueba credenciales y decide la siguiente página |
| Señalar listados como `mostrar listado ref Tabla Mbro` | Composición con fila de datos | Una página lista muchas filas repetidas |
| Señalar `Menu Opc Tabla Mbros` | Página de opciones | Desde aquí nace la baja o la consulta de BD contratadas |
| Señalar `Consultar Ref Baja` y `eliminarRef Tabla` | Consulta + confirmación + acción servidor | Justifica la rama de eliminación del enunciado |
| Señalar `consultar bd Uni Mbro` y `consultar ref bd uni mbro` | Navegación por BDs contratadas | Permite elegir BD y luego referencia |
| Señalar clases `link parameter` | IDs que viajan por enlaces | La selección no es mágica: el enlace transporta claves |

Reglas visuales importantes:

- Página cliente que contiene formulario: rombo blanco desde la página al
  formulario.
- Formulario que envía datos: relación `submit`.
- Servidor que construye respuesta: relación `build`.
- Listado que contiene filas: rombo negro desde la página de listado a la fila.
- Enlace que necesita identificador: `link parameter` unido a la asociación.

## 4. Cómo debe narrarlo Codex durante el recorrido

La explicación debe ser corta y repetible:

1. Qué estoy señalando.
2. Qué propiedad compruebo.
3. Qué frase del enunciado lo justifica.
4. Qué regla AFG aplica.

Ejemplo:

```text
Estoy señalando Contrato. Existe porque el enunciado dice que cada universidad
contrata las bases de datos que le interesan. En BD se convierte en una clase
persistente con FKs a Universidad y BD_Biblio, porque esa contratación tiene
fechas y debe conservarse.
```

## 5. Qué hacer si Visual Paradigm no deja inspeccionar un elemento

Computer Use sirve para enseñar el recorrido visual, pero Visual Paradigm es una
app Java y no siempre expone cada clase o asociación como nodo accesible.

Si ocurre:

- No inventar la propiedad.
- Decir: `esto se ve visualmente, pero la propiedad fina se verifica en export JSON`.
- Contrastar con `visual-paradigm-all-class-diagrams-export.json` y
  `specs/bdbol-afg-spec.json`.
- Usar `97-mapa-clics-computer-use.md` cuando haga falta un orden concreto de
  recorrido y coordenadas del cursor.
- Usar `98-guion-sesion-computer-use.md` cuando se quiera una narración
  completa para ejecutar la sesión delante del alumno.
- Usar `99-evidencia-ui-computer-use-2026-05-22.md` si Computer Use devuelve
  `cgWindowNotFound` o la ventana de VP no aparece capturable.
- Si la captura completa muestra la pantalla de bloqueo de macOS, pedir al
  usuario que desbloquee la sesión antes de continuar con clics UI.
- Volver al lienzo para señalar la forma visual y que el alumno entienda dónde
  está.

La regla pedagógica es separar evidencia:

- Cursor/UI: ayuda a entender dónde está cada elemento y cómo lo audita un
  alumno.
- Export/spec: confirma atributos, colores, estereotipos, multiplicidades y
  agregaciones cuando el clic no devuelve una propiedad fiable.

## 6. Resultado esperado

Al acabar, el alumno debe poder explicar:

- Por qué el BD tiene 8 clases y 8 asociaciones.
- Por qué la Vista Lógica tiene páginas, formularios, servidores, filas de datos
  y link parameters.
- Cómo pasar de una frase del enunciado a una decisión UML concreta.
- Qué se hace en Visual Paradigm para comprobar una clase o asociación.
- Cuándo una propiedad está observada en UI y cuándo está verificada por
  export/spec.
