# BDBiblio Reference Model

## Database Diagram: `BD gest BDBiblio`

Classes and attributes:

| Class | Attributes |
| --- | --- |
| `BD_Biblio` | `id_bd` PK, `nom_bd`, `precio`, `tema` |
| `Referencia_biblio` | `id_ref` PK, `id_bd` FK, `titulo_ref`, `autor_ref`, `tipo_ref`, `resumen` |
| `Contrato` | `id_contrato` PK, `id_uni` FK, `id_bd` FK, `fecha_ini`, `fecha_fin` |
| `Universidad` | `id_uni` PK, `nom_uni`, `cod_uni`, `responsable` |
| `Miembro_Uni` | `NIF_mbro` PK, `id_uni` FK, `nom_bro`, `clave_mbro`, `user`, `email` |
| `EntradaTabla_ref` | `id_ref` PK/FK, `NIF_mbro` PK/FK |
| `Factura` | `num_fact` PK, `fecha_fact`, `importe` |
| `Linea_factura` | `num_fact` PK/FK, `id_contrato` PK/FK |

Associations:

| From | To | Multiplicity |
| --- | --- | --- |
| `Universidad` | `Contrato` | `1` to `1..*` |
| `BD_Biblio` | `Contrato` | `1` to `0..*` |
| `BD_Biblio` | `Referencia_biblio` | `1` to `1..*` |
| `Universidad` | `Miembro_Uni` | `1` to `0..*` |
| `Factura` | `Linea_factura` | `1` to `1..*` |
| `Contrato` | `Linea_factura` | `1` to `1..*` |
| `Referencia_biblio` | `EntradaTabla_ref` | `1` to `0..*` |
| `Miembro_Uni` | `EntradaTabla_ref` | `1` to `0..*` |

Relational note pattern:

```text
BD_biblio=@id_bd+nom_bd+tema+precio
Referencia=@id_ref+cod_bd+autor+tipo_ref
Universidad=@id_uni+nom_uni+responsable+cod_uni
Miembro=@Nif_mbro+id_uni+nom_mbro+clave_mbro+user+email
EntradaTablaRef=@NIF_mbro+@cod_ref
Contrato=@id_contrato+idd_bd+id_uni+fecha_ini+fecha_fin
Factura=@num_fact+fecha_fact+importe
Linea_fact=@num_fact+@id_contrato
```

The note has reference-style inconsistencies (`cod_bd` vs `id_bd`, `cod_ref` vs `id_ref`, `idd_bd`). Preserve this style when reproducing the professor example; for new exams, prefer consistent names from the generated classes.

## Logical Diagram: `vista LOGICO Gestion TablaREfMbro`

Classes:

| Class | Stereotype | Attributes |
| --- | --- | --- |
| `Menu Entrada Mbro` | `pagina cte` | |
| `mbro existente` | `pagina cte` | |
| `mbro nuevo` | `pagina cte` | |
| `intro_user_clave_mbro` | `formulario HTML` | `user`, `clave` |
| `dat_mbro_nuevo` | `formulario HTML` | `NIF_mbro`, `nom_mbro`, `email_mbro`, `clave_uni` |
| `validar mbro` | `pagina servidor` | |
| `mbro seleccionado` | `link parameter` | `NIF_mbro`, `id_uni` |
| `registrar mbro` | `pagina servidor` | |
| `mensaje mbro existe` | `pagina cte` | |
| `mensaje mbro incorrecto` | `pagina cte` | |
| `mostrar user clave mbro` | `pagina cte` | `user`, `clave_mbro` |
| `mensaje_uni_incorrecta` | `pagina cte` | |
| `Consultar Ref Tabal Mbro` | `pagina servidor` | |
| `Menu Opc Tabla Mbros` | `pagina cte` | |
| `uni mbro` | `link parameter` | `id_uni`, `NIF_mbro` |
| `mostrar listado ref Tabla Mbro` | `pagina cte` | `nom_mbro` |
| `ref_baja` | `link parameter` | `id_ref`, `NIF_mbro` |
| `datos referencia Tabla Mbro` | data class | `id_ref`, `titulo`, `autores` |
| `consultar bd Uni Mbro` | `pagina servidor` | |
| `Consultar Ref Baja` | `pagina servidor` | |
| `mostrar ref baja Tabla` | `pagina cte` | `id_ref`, `titulo`, `autores` |
| `mostrar listado bd uni mbro` | `pagina cte` | `cod_uni` |
| `bd uni mbro` | `link parameter` | `id_bd`, `NIF_mbro` |
| `datos bd uni mbro` | data class | `id_bd`, `nom_bd` |
| `confirmar baja` | `formulario HTML` | `respuesta_baja` |
| `consultar ref bd uni mbro` | `pagina servidor` | |
| `eliminarRef Tabla` | `pagina servidor` | |
| `mostrar listado ref  bd uni mbro` | `pagina cte` | `cod_bd`, `nom_bd` |
| `dato ref bd uni mbro` | data class | `id_ref`, `titulo`, `autores` |
| `ref_alta Tabla` | `link parameter` | `id_ref`, `NIF_mbro` |
| `registrar ref alta tabla Ref Mbro` | `pagina servidor` | |

Main flow associations:

```text
Menu Entrada Mbro --link--> mbro existente
Menu Entrada Mbro --link--> mbro nuevo
mbro existente --aggregation--> intro_user_clave_mbro
mbro nuevo --aggregation--> dat_mbro_nuevo
intro_user_clave_mbro --submit--> validar mbro
dat_mbro_nuevo --submit--> registrar mbro
validar mbro --build--> mensaje mbro incorrecto
validar mbro --build--> Consultar Ref Tabal Mbro
validar mbro --link--> Menu Entrada Mbro
registrar mbro --build--> mensaje mbro existe
registrar mbro --build--> mostrar user clave mbro
registrar mbro --build--> mensaje_uni_incorrecta
mostrar user clave mbro --link--> intro_user_clave_mbro
Consultar Ref Tabal Mbro --build--> mostrar listado ref Tabla Mbro
mostrar listado ref Tabla Mbro --composition--> datos referencia Tabla Mbro
mostrar listado ref Tabla Mbro --link--> Menu Opc Tabla Mbros
Menu Opc Tabla Mbros --link/ref_baja--> Consultar Ref Baja
Consultar Ref Baja --build--> mostrar ref baja Tabla
mostrar ref baja Tabla --aggregation--> confirmar baja
confirmar baja --submit--> eliminarRef Tabla
Menu Opc Tabla Mbros --link--> consultar bd Uni Mbro
consultar bd Uni Mbro --build--> mostrar listado bd uni mbro
mostrar listado bd uni mbro --composition--> datos bd uni mbro
mostrar listado bd uni mbro --link/bd uni mbro--> consultar ref bd uni mbro
consultar ref bd uni mbro --build--> mostrar listado ref  bd uni mbro
mostrar listado ref  bd uni mbro --composition--> dato ref bd uni mbro
mostrar listado ref  bd uni mbro --link/ref_alta Tabla--> registrar ref alta tabla Ref Mbro
```

Use this as the canonical pattern for page/form/server/list/detail/action diagrams.
