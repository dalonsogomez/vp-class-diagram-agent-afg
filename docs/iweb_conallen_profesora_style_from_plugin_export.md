# Perfil IWEB/Conallen desde Export JSON del Plugin

## 1. Inventario del archivo

- Archivo fuente: `<user-home>/Developer/ai/uml-class_diagram/resources/vp-uml/profesora/visual-paradigm-plugin-export.json`
- Formato: `VisualParadigmPluginExport`
- Versión: `1.0`
- Proyecto Visual Paradigm: `Gestion_BDBIblio`
- Ruta original del proyecto: `<user-home>/Downloads/Gestion_BDBIblio (2) (2).vpp`
- Diagramas exportados: `2`

## 2. Reglas visuales inferidas

- Color de clase canónico: `RGB(122, 207, 245)`.
- PK: background `RGB(255, 255, 255)`.
- FK: foreground `RGB(255, 0, 0)`.
- Fondo de diagrama: blanco.
- Operaciones de BD: pueden existir en el modelo, pero deben quedar ocultas o no priorizarse en examen.

## 3. Diagramas detectados

### BD gest BDBiblio

- Tipo normalizado: `database`.
- Clases semánticas: `8`.
- Artefactos `AssociationClass` sin nombre: `0`.
- Relaciones: `8`.
- Notas: `1`.
- Estereotipos de clase: `ninguno`.
- Estereotipos de relación: `ninguno`.

Clases BD:
- `Linea_factura`: num_fact [primary_foreign], id_contrato [primary_foreign]
- `EntradaTabla_ref`: id_ref [primary_foreign], NIF_mbro [primary_foreign]
- `Referencia_biblio`: id_ref [primary], id_bd [foreign], título_ref, autor_ref, tipo_ref, resumen
- `Factura`: num_fact [primary], fecha_fact, importe
- `Miembro_Uni`: NIF_mbro [primary], id_uni [foreign], nom_bro, clave_mbro, user, email
- `Universidad`: id_uni [primary], nom_uni, cod_uni, responsable
- `BD_Biblio`: id_bd [primary], nom_bd, precio, tema
- `Contrato`: id_contrato [primary], id_uni [foreign], id_bd [foreign], fecha_ini, fecha_fin

Asociaciones BD:
- `Universidad` (Unspecified) -> `Contrato` (1..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `BD_Biblio` (Unspecified) -> `Contrato` (0..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `BD_Biblio` (Unspecified) -> `Referencia_biblio` (1..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `Universidad` (Unspecified) -> `Miembro_Uni` (0..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `Factura` (Unspecified) -> `Linea_factura` (1..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `Contrato` (Unspecified) -> `Linea_factura` (1..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `Referencia_biblio` (Unspecified) -> `EntradaTabla_ref` (0..*), agregación `none/none`, navegabilidad `unspecified/unspecified`
- `Miembro_Uni` (Unspecified) -> `EntradaTabla_ref` (0..*), agregación `none/none`, navegabilidad `unspecified/unspecified`

Notas del diagrama:
- `<nota sin texto exportado>`

### vista LÓGICO Gestión TablaREfMbro

- Tipo normalizado: `logical_wae`.
- Clases semánticas: `31`.
- Artefactos `AssociationClass` sin nombre: `5`.
- Relaciones: `27`.
- Notas: `0`.
- Estereotipos de clase: `formulario HTML, link parameter, página cte, página servidor`.
- Estereotipos de relación: `build, link, submit`.

Clases Vista Lógica por estereotipo:
- `formulario HTML`: confirmar baja, dat_mbro_nuevo, intro_user_clave_mbro
- `link parameter`: ref_alta Tabla, bd uni mbro, uni mbro, ref_baja, mbro seleccionado
- `página cte`: mensaje_uni_incorrecta, mostrar listado ref  bd uni mbro, mostrar listado bd uni mbro, mostrar ref baja Tabla, Menu Opc Tabla Mbros, mostrar listado ref Tabla Mbro, mensaje mbro existe, mostrar user clave mbro, mensaje mbro incorrecto, mbro nuevo, mbro existente, Menu Entrada Mbro
- `página servidor`: consultar ref bd uni mbro, consultar bd Uni Mbro, eliminarRef Tabla, Consultar Ref Baja, registrar mbro, Consultar Ref Tabal Mbro, validar mbro
- `sin estereotipo`: registrar ref alta tabla Ref Mbro, dato ref bd uni mbro, datos bd uni mbro, datos referencia Tabla Mbro

Relaciones Vista Lógica:
- `Menu Entrada Mbro` -> `mbro existente`; st=`link`; agg=`none/none`; nav=`navigable/unspecified`
- `Menu Entrada Mbro` -> `mbro nuevo`; st=`link`; agg=`none/none`; nav=`navigable/unspecified`
- `mbro existente` -> `intro_user_clave_mbro`; st=`sin estereotipo`; agg=`shared/none`; nav=`unspecified/unspecified`
- `mbro nuevo` -> `dat_mbro_nuevo`; st=`sin estereotipo`; agg=`shared/none`; nav=`unspecified/unspecified`
- `intro_user_clave_mbro` -> `validar mbro`; st=`submit`; agg=`none/none`; nav=`navigable/unspecified`
- `validar mbro` -> `mensaje mbro incorrecto`; st=`build`; agg=`none/none`; nav=`unspecified/unspecified`
- `validar mbro` -> `Consultar Ref Tabal Mbro`; st=`sin estereotipo`; agg=`none/none`; nav=`navigable/unspecified`
- `validar mbro` -> `Menu Entrada Mbro`; st=`link`; agg=`none/none`; nav=`navigable/unspecified`
- `dat_mbro_nuevo` -> `registrar mbro`; st=`submit`; agg=`none/none`; nav=`navigable/unspecified`
- `registrar mbro` -> `mensaje mbro existe`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`
- `registrar mbro` -> `mostrar user clave mbro`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`
- `mostrar user clave mbro` -> `intro_user_clave_mbro`; st=`link`; agg=`none/none`; nav=`navigable/unspecified`
- `Consultar Ref Tabal Mbro` -> `mostrar listado ref Tabla Mbro`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`
- `mostrar listado ref Tabla Mbro` -> `datos referencia Tabla Mbro`; st=`sin estereotipo`; agg=`composite/none`; nav=`unspecified/unspecified`
- `mostrar listado ref Tabla Mbro` -> `Menu Opc Tabla Mbros`; st=`link`; agg=`none/none`; nav=`navigable/unspecified`
- `Menu Opc Tabla Mbros` -> `Consultar Ref Baja` `ref_baja`; st=`sin estereotipo`; agg=`none/none`; nav=`navigable/unspecified`
- `Consultar Ref Baja` -> `mostrar ref baja Tabla`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`
- `mostrar ref baja Tabla` -> `confirmar baja`; st=`sin estereotipo`; agg=`shared/none`; nav=`unspecified/unspecified`
- `confirmar baja` -> `eliminarRef Tabla`; st=`submit`; agg=`none/none`; nav=`unspecified/unspecified`
- `Menu Opc Tabla Mbros` -> `consultar bd Uni Mbro`; st=`sin estereotipo`; agg=`none/none`; nav=`navigable/unspecified`
- `consultar bd Uni Mbro` -> `mostrar listado bd uni mbro`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`
- `mostrar listado bd uni mbro` -> `datos bd uni mbro`; st=`sin estereotipo`; agg=`composite/none`; nav=`unspecified/unspecified`
- `mostrar listado bd uni mbro` -> `consultar ref bd uni mbro` `bd uni mbro`; st=`sin estereotipo`; agg=`none/none`; nav=`navigable/unspecified`
- `consultar ref bd uni mbro` -> `mostrar listado ref  bd uni mbro`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`
- `mostrar listado ref  bd uni mbro` -> `dato ref bd uni mbro`; st=`sin estereotipo`; agg=`composite/none`; nav=`unspecified/unspecified`
- `mostrar listado ref  bd uni mbro` -> `registrar ref alta tabla Ref Mbro`; st=`sin estereotipo`; agg=`none/none`; nav=`navigable/unspecified`
- `registrar mbro` -> `mensaje_uni_incorrecta`; st=`build`; agg=`none/none`; nav=`navigable/unspecified`

## 4. Reglas de nombres

- BD usa nombres de tabla en singular o compuestos con guion bajo: `BD_Biblio`, `Miembro_Uni`, `EntradaTabla_ref`, `Linea_factura`.
- Claves primarias suelen llamarse `id_*`, `NIF_*` o `num_*` según el dominio.
- Claves foráneas repiten el nombre de la clave referenciada: `id_uni`, `id_bd`, `id_contrato`.
- Vista Lógica usa nombres funcionales en minúscula/frase: `validar mbro`, `registrar mbro`, `mostrar listado...`.
- Las clases `datos...` o `dato...` sin estereotipo representan filas/fragmentos compuestos dentro de listados.
- Los `link parameter` reciben el nombre del dato transportado: `bd uni mbro`, `ref_baja`, `ref_alta Tabla`.

## 5. Reglas para generar BD

- Crear solo entidades persistentes reales, entidades asociativas necesarias y registros/históricos exigidos.
- No crear clases para pantallas, acciones, consultas puntuales ni valores derivados.
- Usar clases sin estereotipo, color azul canónico y atributos privados.
- Marcar PK con fondo blanco y FK con texto rojo.
- Usar asociaciones simples sin agregación.
- Mantener el extremo origen con multiplicidad `Unspecified`; poner `0..*`, `1..*` o `1` en el extremo destino solo si se justifica.
- No mostrar getters/setters si reducen legibilidad; las asociaciones y multiplicidades son prioritarias.

## 6. Reglas para generar Vista Lógica

- Usar `<<página cte>>` para páginas visibles al usuario.
- Usar `<<formulario HTML>>` para datos introducidos o confirmados por el usuario.
- Usar `<<página servidor>>` para validaciones, consultas, altas, bajas y registros.
- Usar `<<link parameter>>` cuando una selección transporta identificadores.
- Usar `<<link>>` para navegación o selección, `<<submit>>` para formularios y `<<build>>` para páginas cliente construidas por servidor.
- No usar `<<forward>>` por defecto; solo si el enunciado indica delegación servidor-servidor.
- Agregar formularios a su página cliente con `shared`.
- Componer listados con clases `datos...` sin estereotipo usando `composite`.
- Mantener relación direccional en flujos WAE cuando el export marca navegabilidad.

## 7. Antipatrones

- No usar PlantUML, XMI, Code Engineering o IDE round-trip como salida final.
- No mezclar clases de BD con páginas WAE.
- No inventar clases o relaciones sin trazabilidad al enunciado.
- No persistir datos derivados salvo requisito explícito.
- No contar artefactos `AssociationClass` sin nombre como clases del dominio.
- No generar Mapa de Navegación ni Vista de Componentes salvo petición explícita.

## 8. Prompt reutilizable para Claude/Codex

Actúa como agente experto en UML IWEB/Conallen para Visual Paradigm. Dado un enunciado, analiza cada párrafo, identifica entidades persistentes reales y el proceso web solicitado. Genera exactamente dos `ClassDiagramSpec`: `BD <sistema>` y `Vista Lógica <proceso>`. En BD usa clases sin estereotipo, color `RGB(122,207,245)`, PK con fondo blanco, FK con texto rojo, asociaciones simples y multiplicidades justificadas. En Vista Lógica usa `página cte`, `formulario HTML`, `página servidor`, `link parameter`, relaciones `link`, `submit`, `build`, agregación `shared` página-formulario y composición `composite` listado-datos. Justifica clases, atributos, relaciones y multiplicidades con trazabilidad textual. No entregues PlantUML; aplica el JSON con el plugin para producir `.vpp` nativo editable.

## 9. Checklist de corrección

- BD contiene todas y solo las entidades persistentes necesarias.
- Cada PK/FK está coloreada según el canon.
- Cada FK tiene relación coherente o entidad asociativa justificada.
- Multiplicidades no contradicen el enunciado.
- Vista Lógica cubre el proceso pedido de inicio a fin.
- Formularios, páginas servidor, páginas cliente y link parameters tienen estereotipos correctos.
- No hay diagramas extra en modo examen.
- El resultado final es `.vpp` editable en Visual Paradigm.
