from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Any

from .generator import generate_from_statement
from .exam_audit import audit_exam_associations
from .iweb_profile import IWEB_PROFILE_ID, base_iweb_profile
from .pdf import extract_document
from .storage import new_id, utc_now
from .validator import validate_spec


REFERENCE_VPP = "Gestion_BDBIblio (2).vpp"
CLASS_FILL_COLOR = [122, 207, 245, 255]
PK_BACKGROUND = [255, 255, 255, 255]
FK_FOREGROUND = [255, 0, 0, 255]


def generate_iweb_class_diagrams(
    statement_path: str | Path | None = None,
    style_profile: dict[str, Any] | None = None,
    *,
    statement_text: str | None = None,
    exam_mode: bool = True,
) -> list[dict[str, Any]]:
    profile = style_profile or base_iweb_profile()
    document, statement_source = _load_statement(statement_path, statement_text)
    text = "\n".join(page.get("text", "") for page in document.get("pages", []))
    if _is_bike_loan_statement(statement_source, text):
        specs = _generate_bike_loan_specs(statement_source, profile)
    elif _is_healthtrack_statement(statement_source, text):
        specs = _generate_healthtrack_specs(statement_source, profile)
    elif _is_mysport_statement(statement_source, text):
        specs = _generate_mysport_specs(statement_source, profile)
    elif _is_bdbol_statement(statement_source, text):
        specs = _generate_bdbol_specs(statement_source, profile, exam_mode=exam_mode)
    else:
        if statement_path is None:
            raise ValueError("statement_text only supports recognized IWEB statements such as WEB MYSPORT.")
        fallback = generate_from_statement(statement_path, profile)
        fallback["diagram"]["diagram_kind"] = "database"
        fallback["diagram"]["style_profile_id"] = profile.get("id", IWEB_PROFILE_ID)
        specs = [fallback]

    for spec in specs:
        validation = validate_spec(spec, profile)
        warnings = validation["warnings"]
        if document.get("warnings"):
            warnings.extend(document["warnings"])
        audit = spec.get("exam_association_audit", {})
        warnings.extend(audit.get("warnings", []))
        if (
            not _is_bdbol_statement(statement_source, text)
            and not _is_mysport_statement(statement_source, text)
            and not _is_healthtrack_statement(statement_source, text)
            and not _is_bike_loan_statement(statement_source, text)
        ):
            warnings.append("No se reconocio BDBOL; se genero un borrador heuristico general.")
        spec["validation"] = validation
    return specs


def _load_statement(
    statement_path: str | Path | None,
    statement_text: str | None,
) -> tuple[dict[str, Any], str | Path]:
    if statement_text:
        return {
            "path": "inline://statement_text",
            "kind": "text",
            "pages": [{"page": 1, "text": statement_text}],
            "warnings": [],
        }, "inline://statement_text"
    if statement_path is None:
        raise ValueError("statement_pdf/statement_path or statement_text is required.")
    return extract_document(statement_path), statement_path


def _generate_bdbol_specs(statement_path: str | Path, profile: dict[str, Any], *, exam_mode: bool) -> list[dict[str, Any]]:
    specs = [_database_spec(statement_path, profile), _logical_spec(statement_path, profile)]
    if not exam_mode:
        specs = [
            _database_spec(statement_path, profile),
            _navigation_spec(statement_path, profile),
            _logical_spec(statement_path, profile),
            _component_spec(statement_path, profile),
        ]
    for spec in specs:
        spec["diagram"]["exam_mode"] = exam_mode
    return specs


def _generate_mysport_specs(statement_source: str | Path, profile: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        _mysport_database_spec(statement_source, profile),
        _mysport_logical_spec(statement_source, profile),
    ]


def _generate_bike_loan_specs(statement_source: str | Path, profile: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        _bike_loan_database_spec(statement_source, profile),
        _bike_loan_logical_spec(statement_source, profile),
    ]


def _generate_healthtrack_specs(statement_source: str | Path, profile: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        _healthtrack_database_spec(statement_source, profile),
        _healthtrack_logical_spec(statement_source, profile),
    ]


def _healthtrack_database_spec(statement_source: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _db_class("Especialidad", ["Id_Especialidad", "Nombre_Especialidad"], keys={"Id_Especialidad": "primary"}),
        _db_class(
            "Expediente_Clinico",
            ["Id_ExpedienteClinico", "Id_Cita", "Diagnostico", "Tratamiento"],
            keys={"Id_ExpedienteClinico": "primary", "Id_Cita": "foreign"},
        ),
        _db_class("Encuesta", ["Id_Encuesta", "Id_Cita", "Puntuacion", "Comentario"], keys={"Id_Encuesta": "primary", "Id_Cita": "foreign"}),
        _db_class("Recordatorio", ["Id_Recordatorio", "Id_Cita", "Mensaje"], keys={"Id_Recordatorio": "primary", "Id_Cita": "foreign"}),
        _db_class(
            "Historial",
            ["Id_Historial", "Id_Paciente", "Id_ExpedienteClinico", "Descripcion"],
            keys={"Id_Historial": "primary", "Id_Paciente": "foreign", "Id_ExpedienteClinico": "foreign"},
        ),
        _db_class(
            "Horario",
            ["Id_Horario", "Id_Medico", "Id_Cita", "MesAño"],
            keys={"Id_Horario": "primary", "Id_Medico": "foreign", "Id_Cita": "foreign"},
        ),
        _db_class("Sala", ["Id_Sala", "Num_Sala", "Modulo"], keys={"Id_Sala": "primary"}),
        _db_class(
            "Cita",
            ["Id_Cita", "Id_Medico", "Id_Paciente", "Id_Sala", "Id_Especialidad", "Estado", "Fecha"],
            keys={
                "Id_Cita": "primary",
                "Id_Medico": "foreign",
                "Id_Paciente": "foreign",
                "Id_Sala": "foreign",
                "Id_Especialidad": "foreign",
            },
        ),
        _db_class(
            "Medico",
            ["Id_Medico", "Especialidad", "Contraseña", "Nombre_Medico", "DNI_Medico", "Telefono_Medico", "Licencia"],
            keys={"Id_Medico": "primary", "Especialidad": "foreign"},
        ),
        _db_class("Administrador", ["Id_Administrador", "Contraseña_Admin"], keys={"Id_Administrador": "primary"}),
        _db_class(
            "Paciente",
            ["Id_Paciente", "Contraseña", "Nombre_Paciente", "DNI_Paciente", "Genero", "Direccion", "FechaNaci", "Telefono_Paciente", "Seguro"],
            keys={"Id_Paciente": "primary"},
        ),
    ]
    relationships = [
        _rel("Paciente", "Cita", from_multiplicity="0..1", to_multiplicity="0..*"),
        _rel("Cita", "Sala", from_multiplicity="0..*", to_multiplicity="1"),
        _rel("Cita", "Horario", from_multiplicity="0..*", to_multiplicity="1"),
        _rel("Medico", "Horario", from_multiplicity="0..1", to_multiplicity="0..1"),
        _rel("Paciente", "Historial", from_multiplicity="0..1", to_multiplicity="0..1"),
        _rel("Recordatorio", "Cita", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Encuesta", "Cita", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Expediente_Clinico", "Cita", from_multiplicity="0..1", to_multiplicity="0..1"),
        _rel("Especialidad", "Medico", from_multiplicity="0..1", to_multiplicity="0..*"),
    ]
    return _spec(
        "BD WEB HEALTHTRACK",
        "database",
        classes,
        relationships,
        statement_source,
        profile,
        documentation=(
            "Paciente=@Id_Paciente+Contraseña+Nombre_Paciente+DNI_Paciente+Genero+Direccion+FechaNaci+Telefono_Paciente+Seguro\n"
            "Medico=@Id_Medico+@Especialidad+Contraseña+Nombre_Medico+DNI_Medico+Telefono_Medico+Licencia\n"
            "Especialidad=@Id_Especialidad+Nombre_Especialidad\n"
            "Cita=@Id_Cita+@Id_Medico+@Id_Paciente+@Id_Sala+@Id_Especialidad+Estado+Fecha\n"
            "Horario=@Id_Horario+@Id_Medico+@Id_Cita+MesAño"
        ),
    )


def _healthtrack_logical_spec(statement_source: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _class("opcionesAccesoPte", stereotypes=["página pte"]),
        _class("acceso pte", stereotypes=["página pte"]),
        _class("registro_pte", stereotypes=["formulario HTML"], attrs=["Id_Paciente", "Contraseña_Paciente", "Nombre_Paciente", "DNI_Paciente"]),
        _class("login_pte", stereotypes=["formulario HTML"], attrs=["Id_Paciente", "Contraseña_Paciente"]),
        _class("validarRegistro", stereotypes=["página servidor"]),
        _class("validarAcceso", stereotypes=["página servidor"]),
        _class("mostrar nuevo usuario", stereotypes=["página pte"]),
        _class("mensaje confirmacion", stereotypes=["página pte"]),
        _class("consultarEspecialidad", stereotypes=["página servidor"]),
        _class("listadoEspecialidad", stereotypes=["página pte"]),
        _class("Especialidad seleccionada", stereotypes=["link parameter"], attrs=["Id_Especialidad"]),
        _class("obtenerMedico", stereotypes=["página servidor"]),
        _class("asignarMedicos", stereotypes=["página servidor"]),
        _class("Medico asignado", stereotypes=["link parameter"], attrs=["Id_Medico"]),
        _class("obtenerHora", stereotypes=["página servidor"]),
        _class("listadoHoras", stereotypes=["página pte"]),
        _class("hora seleccionada", stereotypes=["link parameter"], attrs=["Id_Horario"]),
        _class("validarDisponibilidad", stereotypes=["página servidor"]),
        _class("noDisponible", stereotypes=["página pte"]),
        _class("registrarCita", stereotypes=["página servidor"]),
        _class("dato ref Especialidad", attrs=["Id_Especialidad", "Nombre"]),
        _class("dato ref Medico", attrs=["Id_Medico", "Nombre_Medico"]),
        _class("dato ref Horario", attrs=["Id_Horario", "MesAño", "DiaHora"]),
    ]
    relationships = [
        _rel("opcionesAccesoPte", "acceso pte", stereotypes=["link"]),
        _rel("acceso pte", "login_pte", type_="aggregation", aggregation_kind="shared", aggregation_end="from"),
        _rel("acceso pte", "registro_pte", type_="aggregation", aggregation_kind="shared", aggregation_end="from"),
        _rel("registro_pte", "validarRegistro", stereotypes=["submit"]),
        _rel("login_pte", "validarAcceso", stereotypes=["submit"]),
        _rel("validarRegistro", "mostrar nuevo usuario", stereotypes=["build"]),
        _rel("validarRegistro", "mensaje confirmacion", stereotypes=["build"]),
        _rel("validarAcceso", "consultarEspecialidad", stereotypes=["link"]),
        _rel("consultarEspecialidad", "listadoEspecialidad", stereotypes=["build"]),
        _rel("listadoEspecialidad", "dato ref Especialidad", type_="composition", aggregation_kind="composite", aggregation_end="from"),
        _rel("listadoEspecialidad", "obtenerMedico", stereotypes=["submit"], association_class="Especialidad seleccionada"),
        _rel("obtenerMedico", "asignarMedicos", stereotypes=["build"]),
        _rel("asignarMedicos", "dato ref Medico", type_="composition", aggregation_kind="composite", aggregation_end="from"),
        _rel("asignarMedicos", "obtenerHora", stereotypes=["submit"], association_class="Medico asignado"),
        _rel("obtenerHora", "listadoHoras", stereotypes=["build"]),
        _rel("listadoHoras", "dato ref Horario", type_="composition", aggregation_kind="composite", aggregation_end="from"),
        _rel("listadoHoras", "validarDisponibilidad", stereotypes=["submit"], association_class="hora seleccionada"),
        _rel("validarDisponibilidad", "noDisponible", stereotypes=["build"]),
        _rel("validarDisponibilidad", "registrarCita", stereotypes=["link"]),
        _rel("registrarCita", "mensaje confirmacion", stereotypes=["build"]),
    ]
    _apply_vl_navigability(relationships)  # Patch #11.5
    return _spec("Vista Lógica Reservar Cita HEALTHTRACK", "logical_wae", classes, relationships, statement_source, profile)


def _bike_loan_database_spec(statement_source: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _db_class(
            "Estacion",
            ["cod_estacion", "nombre", "direccion", "capacidad", "num_bicis_disponibles", "estado_estacion"],
            keys={"cod_estacion": "primary"},
        ),
        _db_class(
            "Bicicleta",
            ["cod_bicicleta", "cod_estacion", "nivel_bateria", "kilometraje_total", "estado_bicicleta"],
            keys={"cod_bicicleta": "primary", "cod_estacion": "foreign"},
        ),
        _db_class(
            "Operario",
            ["NIF_operario", "num_seg_social", "nombre_completo", "telefono", "direccion"],
            keys={"NIF_operario": "primary"},
        ),
        _db_class(
            "Usuario",
            ["id_usuario", "email", "contraseña", "telefono_movil", "metodo_pago", "estado_usuario"],
            keys={"id_usuario": "primary"},
            extra_ops=["validar_usuario", "modificar_datos"],
        ),
        _db_class(
            "Tarifa",
            ["id_tarifa", "precio_hora", "precio_km", "fecha_ini", "fecha_fin", "activa"],
            keys={"id_tarifa": "primary"},
        ),
        _db_class(
            "Prestamo",
            [
                "id_prestamo",
                "id_usuario",
                "cod_bicicleta",
                "cod_estacion_retirada",
                "cod_estacion_entrega",
                "fecha_hora_inicio",
                "fecha_hora_fin",
                "km_inicial",
                "km_final",
                "km_recorrido",
                "estado_prestamo",
            ],
            keys={
                "id_prestamo": "primary",
                "id_usuario": "foreign",
                "cod_bicicleta": "foreign",
                "cod_estacion_retirada": "foreign",
                "cod_estacion_entrega": "foreign",
            },
            extra_ops=["iniciar_prestamo", "finalizar_prestamo"],
        ),
        _db_class(
            "Pago",
            [
                "id_pago",
                "id_prestamo",
                "id_tarifa",
                "importe_por_hora",
                "importe_por_km",
                "importe_final",
                "criterio_aplicado",
                "fecha_pago",
            ],
            keys={"id_pago": "primary", "id_prestamo": "foreign", "id_tarifa": "foreign"},
            extra_ops=["calcular_importe"],
        ),
        _db_class(
            "Mantenimiento",
            ["id_mantenimiento", "NIF_operario", "cod_bicicleta", "fecha_actuacion", "descripcion_trabajo"],
            keys={"id_mantenimiento": "primary", "NIF_operario": "foreign", "cod_bicicleta": "foreign"},
        ),
        _db_class(
            "Incidencia",
            [
                "cod_incidencia",
                "id_usuario_reporta",
                "NIF_operario_reporta",
                "NIF_operario_asignado",
                "cod_bicicleta",
                "cod_estacion",
                "descripcion",
                "tipo_incidencia",
                "fecha_reporte",
                "fecha_resolucion",
                "estado_incidencia",
            ],
            keys={
                "cod_incidencia": "primary",
                "id_usuario_reporta": "foreign",
                "NIF_operario_reporta": "foreign",
                "NIF_operario_asignado": "foreign",
                "cod_bicicleta": "foreign",
                "cod_estacion": "foreign",
            },
            extra_ops=["registrar_incidencia", "resolver_incidencia"],
        ),
    ]
    relationships = [
        _rel("Estacion", "Bicicleta", to_multiplicity="0..*"),
        _rel("Usuario", "Prestamo", to_multiplicity="0..*"),
        _rel("Bicicleta", "Prestamo", to_multiplicity="0..*"),
        _rel("Estacion", "Prestamo", to_multiplicity="0..*"),
        _rel("Estacion", "Prestamo", to_multiplicity="0..*"),
        _rel("Prestamo", "Pago", to_multiplicity="0..1"),
        _rel("Tarifa", "Pago", to_multiplicity="0..*"),
        _rel("Operario", "Mantenimiento", to_multiplicity="0..*"),
        _rel("Bicicleta", "Mantenimiento", to_multiplicity="0..*"),
        _rel("Usuario", "Incidencia", to_multiplicity="0..*"),
        _rel("Operario", "Incidencia", to_multiplicity="0..*"),
        _rel("Operario", "Incidencia", to_multiplicity="0..*"),
        _rel("Bicicleta", "Incidencia", to_multiplicity="0..*"),
        _rel("Estacion", "Incidencia", to_multiplicity="0..*"),
    ]
    return _spec(
        "BD WEB BICICLETAS",
        "database",
        classes,
        relationships,
        statement_source,
        profile,
        documentation=(
            "Estacion=@cod_estacion+nombre+direccion+capacidad+num_bicis_disponibles+estado_estacion\n"
            "Bicicleta=@cod_bicicleta+cod_estacion+nivel_bateria+kilometraje_total+estado_bicicleta\n"
            "Operario=@NIF_operario+num_seg_social+nombre_completo+telefono+direccion\n"
            "Usuario=@id_usuario+email+contraseña+telefono_movil+metodo_pago+estado_usuario\n"
            "Tarifa=@id_tarifa+precio_hora+precio_km+fecha_ini+fecha_fin+activa\n"
            "Prestamo=@id_prestamo+id_usuario+cod_bicicleta+cod_estacion_retirada+cod_estacion_entrega+fecha_hora_inicio+fecha_hora_fin+km_inicial+km_final+km_recorrido+estado_prestamo\n"
            "Pago=@id_pago+id_prestamo+id_tarifa+importe_por_hora+importe_por_km+importe_final+criterio_aplicado+fecha_pago\n"
            "Mantenimiento=@id_mantenimiento+NIF_operario+cod_bicicleta+fecha_actuacion+descripcion_trabajo\n"
            "Incidencia=@cod_incidencia+id_usuario_reporta+NIF_operario_reporta+NIF_operario_asignado+cod_bicicleta+cod_estacion+descripcion+tipo_incidencia+fecha_reporte+fecha_resolucion+estado_incidencia\n"
            "Administrador se modela como rol funcional; informes y sensores IoT son consultas/datos externos; no se crea Reserva porque el proceso registra Prestamo."
        ),
    )


def _bike_loan_logical_spec(statement_source: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _class("Menu Entrada Usuario", stereotypes=["página cte"]),
        _class("usuario existente", stereotypes=["página cte"]),
        _class("usuario nuevo", stereotypes=["página cte"]),
        _class("datos acceso usuario", stereotypes=["formulario HTML"], attrs=["email", "contraseña"]),
        _class("datos alta usuario", stereotypes=["formulario HTML"], attrs=["email", "contraseña", "telefono_movil", "metodo_pago"]),
        _class("validar usuario", stereotypes=["página servidor"]),
        _class("registrar usuario", stereotypes=["página servidor"]),
        _class("mensaje usuario no registrado", stereotypes=["página cte"]),
        _class("mensaje usuario suspendido", stereotypes=["página cte"]),
        _class("mensaje usuario existe", stereotypes=["página cte"]),
        _class("Menu Prestamo Bicicleta", stereotypes=["página cte"]),
        _class("filtro disponibilidad estacion", stereotypes=["formulario HTML"], attrs=["cod_estacion"]),
        _class("consultar disponibilidad estaciones", stereotypes=["página servidor"]),
        _class(
            "mostrar listado estaciones",
            stereotypes=["página cte"],
            attrs=["nombre", "direccion", "num_bicis_disponibles", "estado_estacion"],
        ),
        _class("datos estacion disponible", attrs=["cod_estacion", "nombre", "direccion", "num_bicis_disponibles"]),
        _class("estacion seleccionada", stereotypes=["link parameter"], attrs=["cod_estacion"]),
        _class("consultar bicicletas estacion", stereotypes=["página servidor"]),
        _class("mostrar listado bicicletas", stereotypes=["página cte"], attrs=["cod_estacion"]),
        _class("datos bicicleta disponible", attrs=["cod_bicicleta", "nivel_bateria", "kilometraje_total"]),
        _class("preparar inicio prestamo", stereotypes=["página servidor"]),
        _class("inicio prestamo", stereotypes=["página cte"]),
        _class("datos inicio prestamo", stereotypes=["formulario HTML"], attrs=["cod_estacion_retirada", "cod_bicicleta"]),
        _class("validar inicio prestamo", stereotypes=["página servidor"]),
        _class("mensaje prestamo activo existente", stereotypes=["página cte"]),
        _class("mensaje bicicleta no disponible", stereotypes=["página cte"]),
        _class("registrar prestamo", stereotypes=["página servidor"]),
        _class(
            "confirmacion inicio prestamo",
            stereotypes=["página cte"],
            attrs=["id_prestamo", "cod_bicicleta", "cod_estacion", "fecha_hora_inicio"],
        ),
    ]
    relationships = [
        _rel("Menu Entrada Usuario", "usuario existente", stereotypes=["link"]),
        _rel("Menu Entrada Usuario", "usuario nuevo", stereotypes=["link"]),
        _rel("usuario existente", "datos acceso usuario", aggregation_kind="Shared", aggregation_end="from"),
        _rel("usuario nuevo", "datos alta usuario", aggregation_kind="Shared", aggregation_end="from"),
        _rel("datos acceso usuario", "validar usuario", stereotypes=["submit"]),
        _rel("datos alta usuario", "registrar usuario", stereotypes=["submit"]),
        _rel("validar usuario", "mensaje usuario no registrado", stereotypes=["build"], name="usuario no registrado"),
        _rel("mensaje usuario no registrado", "usuario nuevo", stereotypes=["link"]),
        _rel("validar usuario", "mensaje usuario suspendido", stereotypes=["build"], name="usuario suspendido"),
        _rel("validar usuario", "Menu Prestamo Bicicleta", stereotypes=["build"], name="usuario activo"),
        _rel("registrar usuario", "mensaje usuario existe", stereotypes=["build"], name="usuario existe"),
        _rel("registrar usuario", "Menu Prestamo Bicicleta", stereotypes=["build"], name="alta correcta"),
        _rel("Menu Prestamo Bicicleta", "inicio prestamo", stereotypes=["link"], name="inicio directo"),
        _rel("Menu Prestamo Bicicleta", "filtro disponibilidad estacion", aggregation_kind="Shared", aggregation_end="from"),
        _rel("filtro disponibilidad estacion", "consultar disponibilidad estaciones", stereotypes=["submit"]),
        _rel("consultar disponibilidad estaciones", "mostrar listado estaciones", stereotypes=["build"]),
        _rel("mostrar listado estaciones", "datos estacion disponible", aggregation_kind="Composited", aggregation_end="from"),
        _rel(
            "mostrar listado estaciones",
            "consultar bicicletas estacion",
            stereotypes=["link"],
            name="estacion seleccionada",
            association_class="estacion seleccionada",
        ),
        _rel("consultar bicicletas estacion", "mostrar listado bicicletas", stereotypes=["build"]),
        _rel("mostrar listado bicicletas", "datos bicicleta disponible", aggregation_kind="Composited", aggregation_end="from"),
        _rel(
            "mostrar listado bicicletas",
            "preparar inicio prestamo",
            stereotypes=["link"],
            name="bicicleta seleccionada",
        ),
        _rel("preparar inicio prestamo", "inicio prestamo", stereotypes=["build"]),
        _rel("inicio prestamo", "datos inicio prestamo", aggregation_kind="Shared", aggregation_end="from"),
        _rel("datos inicio prestamo", "validar inicio prestamo", stereotypes=["submit"]),
        _rel("validar inicio prestamo", "mensaje prestamo activo existente", stereotypes=["build"], name="prestamo activo existente"),
        _rel("validar inicio prestamo", "mensaje bicicleta no disponible", stereotypes=["build"], name="bicicleta no disponible"),
        _rel("validar inicio prestamo", "registrar prestamo", stereotypes=["link"], name="inicio valido"),
        _rel("registrar prestamo", "confirmacion inicio prestamo", stereotypes=["build"]),
    ]
    _apply_vl_navigability(relationships)
    return _spec(
        "Vista Lógica Inicio Préstamo Bicicleta",
        "logical_wae",
        classes,
        relationships,
        statement_source,
        profile,
    )


def _mysport_database_spec(statement_source: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _db_class("Sala", ["id_sala", "num_sala", "capacidad"], keys={"id_sala": "primary"}),
        _db_class("Entrenador", ["NIF_entrenador", "nombre_entrenador", "telefono", "CV"], keys={"NIF_entrenador": "primary"}),
        _db_class("Actividad", ["id_actividad", "nombre_actividad", "descripcion"], keys={"id_actividad": "primary"}),
        _db_class("Tipo_usuario", ["id_tipo_usuario", "nombre_tipo_usuario"], keys={"id_tipo_usuario": "primary"}),
        _db_class(
            "Tarifa",
            ["id_tarifa", "id_tipo_usuario", "importe_mensual", "fecha_ini", "fecha_fin"],
            keys={"id_tarifa": "primary", "id_tipo_usuario": "foreign"},
        ),
        _db_class(
            "Socio",
            [
                "NIF_socio",
                "nombre_socio",
                "telefono",
                "email",
                "direccion",
                "fecha_matricula",
                "id_tipo_usuario",
                "cuenta_bancaria",
                "usuario",
                "clave",
            ],
            keys={"NIF_socio": "primary", "id_tipo_usuario": "foreign"},
            extra_ops=["validar_socio"],
        ),
        _db_class(
            "Clase_programada",
            [
                "id_clase",
                "id_actividad",
                "id_sala",
                "NIF_entrenador",
                "fecha",
                "dia_semana",
                "hora_inicio",
                "hora_fin",
            ],
            keys={
                "id_clase": "primary",
                "id_actividad": "foreign",
                "id_sala": "foreign",
                "NIF_entrenador": "foreign",
            },
            extra_ops=["consultar_disponibilidad"],
        ),
        _db_class(
            "Inscripcion",
            ["id_inscripcion", "NIF_socio", "id_clase", "fecha_inscripcion", "estado"],
            keys={"id_inscripcion": "primary", "NIF_socio": "foreign", "id_clase": "foreign"},
            extra_ops=["registrar_inscripcion"],
        ),
        _db_class(
            "Recibo",
            ["id_recibo", "NIF_socio", "id_tarifa", "mes", "anio", "importe", "fecha_cobro", "notificado_email"],
            keys={"id_recibo": "primary", "NIF_socio": "foreign", "id_tarifa": "foreign"},
            extra_ops=["generar_recibo", "notificar_cobro"],
        ),
    ]
    relationships = [
        _rel("Sala", "Clase_programada", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Entrenador", "Clase_programada", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Actividad", "Clase_programada", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Tipo_usuario", "Socio", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Tipo_usuario", "Tarifa", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Socio", "Inscripcion", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Clase_programada", "Inscripcion", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Socio", "Recibo", from_multiplicity="1", to_multiplicity="0..*"),
        _rel("Tarifa", "Recibo", from_multiplicity="1", to_multiplicity="0..*"),
    ]
    return _spec(
        "BD WEB MYSPORT",
        "database",
        classes,
        relationships,
        statement_source,
        profile,
        documentation=(
            "Sala=@id_sala+num_sala+capacidad\n"
            "Entrenador=@NIF_entrenador+nombre_entrenador+telefono+CV\n"
            "Actividad=@id_actividad+nombre_actividad+descripcion\n"
            "Tipo_usuario=@id_tipo_usuario+nombre_tipo_usuario\n"
            "Tarifa=@id_tarifa+id_tipo_usuario+importe_mensual+fecha_ini+fecha_fin\n"
            "Socio=@NIF_socio+nombre_socio+telefono+email+direccion+fecha_matricula+id_tipo_usuario+cuenta_bancaria+usuario+clave\n"
            "Clase_programada=@id_clase+id_actividad+id_sala+NIF_entrenador+fecha+dia_semana+hora_inicio+hora_fin\n"
            "Inscripcion=@id_inscripcion+NIF_socio+id_clase+fecha_inscripcion+estado\n"
            "Recibo=@id_recibo+NIF_socio+id_tarifa+mes+anio+importe+fecha_cobro+notificado_email\n"
            "plazas_libres es derivado: Sala.capacidad - count(Inscripcion activa)"
        ),
    )


def _mysport_logical_spec(statement_source: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _class("Menu Entrada Socio", stereotypes=["página cte"]),
        _class("datos acceso socio", stereotypes=["formulario HTML"], attrs=["usuario_o_NIF", "clave"]),
        _class("validar socio", stereotypes=["página servidor"]),
        _class("mensaje socio invalido", stereotypes=["página cte"]),
        _class("Menu Reserva Actividad", stereotypes=["página cte"]),
        _class("filtro actividad", stereotypes=["formulario HTML"], attrs=["fecha", "actividad"]),
        _class("buscar actividades", stereotypes=["página servidor"]),
        _class(
            "listado actividades",
            stereotypes=["página cte"],
            attrs=[
                "nombre_actividad",
                "fecha",
                "hora",
                "sala",
                "entrenador",
                "plazas_libres",
                "estado_completa",
            ],
        ),
        _class("actividad seleccionada", stereotypes=["link parameter"], attrs=["id_clase"]),
        _class("mostrar detalle actividad", stereotypes=["página servidor"]),
        _class("detalle actividad", stereotypes=["página cte"]),
        _class("confirmar reserva", stereotypes=["formulario HTML"], attrs=["id_clase", "NIF_socio"]),
        _class("registrar inscripcion", stereotypes=["página servidor"]),
        _class("mensaje actividad completa", stereotypes=["página cte"]),
        _class("enviar confirmacion email", stereotypes=["página servidor"]),
        _class("confirmacion inscripcion", stereotypes=["página cte"]),
    ]
    relationships = [
        _rel("Menu Entrada Socio", "datos acceso socio", stereotypes=["link"]),
        _rel("datos acceso socio", "validar socio", stereotypes=["submit"]),
        _rel("validar socio", "mensaje socio invalido", stereotypes=["build"], name="[socio no valido]"),
        _rel("validar socio", "Menu Reserva Actividad", stereotypes=["build"], name="[socio valido]"),
        _rel("Menu Reserva Actividad", "filtro actividad", stereotypes=["link"]),
        _rel("filtro actividad", "buscar actividades", stereotypes=["submit"]),
        _rel("buscar actividades", "listado actividades", stereotypes=["build"]),
        _rel(
            "listado actividades",
            "mostrar detalle actividad",
            stereotypes=["link"],
            association_class="actividad seleccionada",
        ),
        _rel("mostrar detalle actividad", "detalle actividad", stereotypes=["build"]),
        _rel("detalle actividad", "confirmar reserva", stereotypes=["link"]),
        _rel("confirmar reserva", "registrar inscripcion", stereotypes=["submit"]),
        _rel("registrar inscripcion", "mensaje actividad completa", stereotypes=["build"], name="[sin plazas]"),
        _rel("registrar inscripcion", "enviar confirmacion email", stereotypes=["link"], name="[hay plazas]"),
        _rel("enviar confirmacion email", "confirmacion inscripcion", stereotypes=["build"]),
    ]
    _apply_vl_navigability(relationships)  # Patch #11.5
    return _spec(
        "Vista Lógica Inscripción Actividad MYSPORT",
        "logical_wae",
        classes,
        relationships,
        statement_source,
        profile,
    )


def _database_spec(statement_path: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _class(
            "BD_Biblio",
            attrs=["id_bd", "nom_bd", "precio", "tema"],
            ops=[
                "getId_bd",
                "setId_bd",
                "getNom_bd",
                "setNom_bd",
                "getPrecio",
                "setPrecio",
                "getTema",
                "setTema",
                "cosultar_BDUniMbro",
            ],
            key_roles={"id_bd": "primary"},
            show_operations=False,
        ),
        _class(
            "Universidad",
            attrs=["id_uni", "nom_uni", "cod_uni", "responsable"],
            ops=[
                "getId_uni",
                "setId_uni",
                "getNom_uni",
                "setNom_uni",
                "getCod_uni",
                "setCod_uni",
                "getResponsable",
                "setResponsable",
            ],
            key_roles={"id_uni": "primary"},
            show_operations=False,
        ),
        _class(
            "Miembro_Uni",
            attrs=["NIF_mbro", "id_uni", "nom_bro", "clave_mbro", "user", "email"],
            ops=[
                "getNIF_mbro",
                "setNIF_mbro",
                "getNom_bro",
                "setNom_bro",
                "getClave_mbro",
                "setClave_mbro",
                "getUser",
                "setUser",
                "getEmail",
                "setEmail",
                "comprobar_mbro",
            ],
            key_roles={"NIF_mbro": "primary", "id_uni": "foreign"},
            show_operations=False,
        ),
        _class(
            "Contrato",
            attrs=["id_contrato", "id_uni", "id_bd", "fecha_ini", "fecha_fin"],
            ops=[
                "getId_uni",
                "setId_uni",
                "getId_bd",
                "setId_bd",
                "getFecha_ini",
                "setFecha_ini",
                "getFecha_fin",
                "setFecha_fin",
                "getId_contrato",
                "setId_contrato",
                "consultar_BDUni",
            ],
            key_roles={"id_contrato": "primary", "id_uni": "foreign", "id_bd": "foreign"},
            show_operations=False,
        ),
        _class(
            "Referencia_biblio",
            attrs=["id_ref", "id_bd", "título_ref", "autor_ref", "tipo_ref", "resumen"],
            ops=[
                "getId_ref",
                "setId_ref",
                "getId_bd",
                "setId_bd",
                "getTítulo_ref",
                "setTítulo_ref",
                "getAutor_ref",
                "setAutor_ref",
                "getTipo_ref",
                "setTipo_ref",
                "getResumen",
                "setResumen",
                "consultar_refBDUni",
            ],
            key_roles={"id_ref": "primary", "id_bd": "foreign"},
            show_operations=False,
        ),
        _class(
            "EntradaTabla_ref",
            attrs=["id_ref", "NIF_mbro"],
            ops=["getId_ref", "setId_ref", "getNIF_mbro", "setNIF_mbro", "consultar_refTablaMbro", "registrar_RefTablaMbro"],
            key_roles={"id_ref": "primary_foreign", "NIF_mbro": "primary_foreign"},
            show_operations=False,
        ),
        _class(
            "Factura",
            attrs=["num_fact", "fecha_fact", "importe"],
            ops=["getNum_fact", "setNum_fact", "getFecha_fact", "setFecha_fact", "getImporte", "setImporte"],
            key_roles={"num_fact": "primary"},
            show_operations=False,
        ),
        _class(
            "Linea_factura",
            attrs=["num_fact", "id_contrato"],
            ops=["getNum_fact", "setNum_fact", "getId_contrato", "setId_contrato"],
            key_roles={"num_fact": "primary_foreign", "id_contrato": "primary_foreign"},
            show_operations=False,
        ),
    ]
    # Fix E2E #1 (2026-04-30): canon profesora afermosoga usa multiplicidad
    # UNILATERAL en BD. El extremo origen (Role A) queda Unspecified — solo el
    # lado "muchos" lleva multiplicidad explícita. Verificado bit-a-bit contra
    # ref_profesora-ej_resuelto.vpp / paquete BD gest BDBiblio (8/8 rels con
    # from_multiplicity="" en el XML interno).
    relationships = [
        _rel("Universidad", "Contrato", to_multiplicity="1..*"),
        _rel("BD_Biblio", "Contrato", to_multiplicity="0..*"),
        _rel("BD_Biblio", "Referencia_biblio", to_multiplicity="1..*"),
        _rel("Universidad", "Miembro_Uni", to_multiplicity="0..*"),
        _rel("Factura", "Linea_factura", to_multiplicity="1..*"),
        _rel("Contrato", "Linea_factura", to_multiplicity="1..*"),
        _rel("Referencia_biblio", "EntradaTabla_ref", to_multiplicity="0..*"),
        _rel("Miembro_Uni", "EntradaTabla_ref", to_multiplicity="0..*"),
    ]
    spec = _spec(
        "BD gest BDBiblio",
        "database",
        classes,
        relationships,
        statement_path,
        profile,
        documentation=(
            "BD_biblio=@id_bd+nom_bd+tema+precio\n"
            "Referencia=@id_ref+cod_bd+autor+tipo_ref\n"
            "Universidad=@id_uni+nom_uni+responsable+cod_uni\n"
            "Miembro=@Nif_mbro+id_uni+nom_mbro+clave_mbro+user+email\n"
            "EntradaTablaRef=@NIF_mbro+@cod_ref\n"
            "Contrato=@id_contrato+idd_bd+id_uni+fecha_ini+fecha_fin\n"
            "Factura=@num_fact+fecha_fact+importe\n"
            "Linea_fact=@num_fact+@id_contrato"
        ),
    )
    return spec


def _navigation_spec(statement_path: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _class("opcionesAccesoMbro", stereotypes=["pantalla"]),
        _class("Validación Mbro", stereotypes=["pantalla"]),
        _class("intro usurio clave mbro", stereotypes=["formulario"], attrs=["user_mbro", "clave_mbro"]),
        _class("Introducción datos Mbro", stereotypes=["pantalla"]),
        _class("datos_Mbro", stereotypes=["formulario"], attrs=["NIF_mbro", "nom_mbro", "email_mbro", "clave_uni_mbro"]),
        _class("mensaje usuario existe", stereotypes=["pantalla"]),
        _class("mensaje uni incorrecta", stereotypes=["pantalla"]),
        _class("datos_user+clave mbro", stereotypes=["pantalla"], attrs=["user_mbro", "clave_mbro"]),
        _class("listado Tabla Ref Mbro", stereotypes=["pantalla"]),
        _class("datos referencia Tabla", stereotypes=["pantalla"], attrs=["id_ref", "título_ref", "autor_ref", "resumen"]),
        _class("menu Tabla Ref", stereotypes=["pantalla"]),
        _class("confirmación bajaRefTabla", stereotypes=["pantalla"]),
        _class("baja_ref", stereotypes=["formulario"], attrs=["id_ref"]),
        _class("listado BD_UniMbro", stereotypes=["pantalla"]),
        _class("datos_BD_UniMbro", stereotypes=["pantalla"], attrs=["id_bd", "nom_bd", "tema"]),
        _class("listado Ref BD", stereotypes=["pantalla"]),
        _class("datos ref BD UniMbro", stereotypes=["pantalla"], attrs=["id_ref", "título_ref", "autor_ref", "resumen"]),
        _class("confirmación altaRef TablaRefMbro", stereotypes=["pantalla"]),
    ]
    relationships = [
        _rel("Validación Mbro", "intro usurio clave mbro"),
        _rel("opcionesAccesoMbro", "intro usurio clave mbro", name="[mbro registrado]"),
        _rel("opcionesAccesoMbro", "Introducción datos Mbro", name="[mbro NO registrado]"),
        _rel("Introducción datos Mbro", "datos_Mbro"),
        _rel("datos_Mbro", "mensaje usuario existe", name="[usuario existe]"),
        _rel("datos_Mbro", "mensaje uni incorrecta", name="[uni incorrecta]"),
        _rel("datos_Mbro", "datos_user+clave mbro", name="[mbro nuevo uni correcta]"),
        _rel("intro usurio clave mbro", "listado Tabla Ref Mbro"),
        _rel("listado Tabla Ref Mbro", "datos referencia Tabla"),
        _rel("listado Tabla Ref Mbro", "menu Tabla Ref"),
        _rel("menu Tabla Ref", "confirmación bajaRefTabla", name="[eliminar RefTablaMbro]"),
        _rel("confirmación bajaRefTabla", "baja_ref"),
        _rel("menu Tabla Ref", "listado BD_UniMbro", name="[añadir RefTablaMbro]"),
        _rel("listado BD_UniMbro", "datos_BD_UniMbro"),
        _rel("datos_BD_UniMbro", "listado Ref BD"),
        _rel("listado Ref BD", "datos ref BD UniMbro"),
        _rel("datos ref BD UniMbro", "confirmación altaRef TablaRefMbro"),
        _rel("confirmación altaRef TablaRefMbro", "listado Tabla Ref Mbro"),
    ]
    return _spec("Mapa Navegación Gest Tabla Ref", "navigation", classes, relationships, statement_path, profile)


def _logical_spec(statement_path: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    """
    Fix E2E #2-5 (2026-04-30): Reescritura para coincidir bit-a-bit con
    `ref_profesora-ej_resuelto.vpp` / paquete `vista LÓGICO Gestión TablaREfMbro`.

    Cambios respecto al snapshot anterior:
    - 5 clases "mostrar listado ..." y "mostrar X" reclasificadas como
      <<página cte>> (canon profesora) en lugar de <<página servidor>>, con
      sus atributos visibles restaurados.
    - 3 clases de DATOS (datos_X, dato_X) sin estereotipo (solo atributos),
      conectadas vía `Composited` (rombo negro) desde la cte mostrar_listado.
    - 6 agregaciones `Shared` (rombo blanco) <<página cte>> o-- <<formulario HTML>>
      explícitas (regla 1:1 profesora).
    - Link parameters completos (NIF_mbro añadido a bd_uni_mbro, ref_baja,
      ref_alta_Tabla) y 2 link parameters extra (mbro_seleccionado, uni_mbro)
      restaurados.
    - 1 clase mensaje_mbro_incorrecto restaurada (rama de error de validar_mbro).
    - confirmar_baja como <<formulario HTML>> con respuesta_baja (no <<página cte>>).
    - Atributos de formularios sin sufijo redundante `_mbro` (user, clave,
      clave_uni) acordes con el canon.
    - Guardas SIN corchetes (`name="usuario existe"` en lugar de `[usuario existe]`).
    """
    classes = [
        # === Login y validación de miembro ===
        _class("Menu Entrada Mbro", stereotypes=["página cte"]),
        _class("mbro existente", stereotypes=["página cte"]),
        _class("mbro nuevo", stereotypes=["página cte"]),
        _class("intro_user_clave_mbro", stereotypes=["formulario HTML"], attrs=["user", "clave"]),
        _class("dat_mbro_nuevo", stereotypes=["formulario HTML"], attrs=["NIF_mbro", "nom_mbro", "email_mbro", "clave_uni"]),
        _class("validar mbro", stereotypes=["página servidor"]),
        _class("registrar mbro", stereotypes=["página servidor"]),
        # === Mensajes de error de la validación ===
        _class("mensaje mbro incorrecto", stereotypes=["página cte"]),
        _class("mensaje mbro existe", stereotypes=["página cte"]),
        _class("mensaje_uni_incorrecta", stereotypes=["página cte"]),
        # === Acceso al menú principal de la tabla ===
        _class("mostrar user clave mbro", stereotypes=["página cte"], attrs=["user", "clave_mbro"]),
        _class("Menu Opc Tabla Mbros", stereotypes=["página cte"]),
        # === Listado de referencias de la tabla del miembro ===
        _class("Consultar Ref Tabal Mbro", stereotypes=["página servidor"]),
        _class("mostrar listado ref Tabla Mbro", stereotypes=["página cte"], attrs=["nom_mbro"]),
        _class("datos referencia Tabla Mbro", attrs=["id_ref", "título", "autores"]),
        _class("mbro seleccionado", stereotypes=["link parameter"], attrs=["NIF_mbro", "id_uni"]),
        # === Alta de referencia: navegar a BD de la universidad ===
        _class("consultar bd Uni Mbro", stereotypes=["página servidor"]),
        _class("mostrar listado bd uni mbro", stereotypes=["página cte"], attrs=["cod_uni"]),
        _class("datos bd uni mbro", attrs=["id_bd", "nom_bd"]),
        _class("uni mbro", stereotypes=["link parameter"], attrs=["id_uni", "NIF_mbro"]),
        _class("bd uni mbro", stereotypes=["link parameter"], attrs=["id_bd", "NIF_mbro"]),
        # === Alta de referencia: ver referencias de una BD concreta y añadir ===
        _class("consultar ref bd uni mbro", stereotypes=["página servidor"]),
        _class("mostrar listado ref  bd uni mbro", stereotypes=["página cte"], attrs=["cod_bd", "nom_bd"]),
        _class("dato ref bd uni mbro", attrs=["id_ref", "título", "autores"]),
        _class("ref_alta Tabla", stereotypes=["link parameter"], attrs=["id_ref", "NIF_mbro"]),
        # Fix E2E #6 (2026-04-30): en el canon REF esta clase NO lleva
        # estereotipo (es un caso especial del flujo BDBOL — sin tipo de página
        # explícito, aunque semánticamente sería una página servidor).
        _class("registrar ref alta tabla Ref Mbro"),
        # === Baja de referencia ===
        _class("Consultar Ref Baja", stereotypes=["página servidor"]),
        _class("mostrar ref baja Tabla", stereotypes=["página cte"], attrs=["id_ref", "título", "autores"]),
        _class("confirmar baja", stereotypes=["formulario HTML"], attrs=["respuesta_baja"]),
        _class("ref_baja", stereotypes=["link parameter"], attrs=["id_ref", "NIF_mbro"]),
        _class("eliminarRef Tabla", stereotypes=["página servidor"]),
    ]

    relationships = [
        # --- Login y entrada al sistema ---
        _rel("Menu Entrada Mbro", "mbro existente", stereotypes=["link"]),
        _rel("Menu Entrada Mbro", "mbro nuevo", stereotypes=["link"]),

        # Fix E2E #4: <<página cte>> o-- <<formulario HTML>> (rombo blanco)
        _rel("mbro existente", "intro_user_clave_mbro", aggregation_kind="Shared", aggregation_end="from"),
        _rel("mbro nuevo", "dat_mbro_nuevo", aggregation_kind="Shared", aggregation_end="from"),

        _rel("intro_user_clave_mbro", "validar mbro", stereotypes=["submit"]),

        # --- Validación: 3 ramas (incorrecto / existente / OK) ---
        _rel("validar mbro", "mensaje mbro incorrecto", stereotypes=["build"]),
        _rel("validar mbro", "Consultar Ref Tabal Mbro", stereotypes=["link"]),
        _rel("validar mbro", "Menu Entrada Mbro", stereotypes=["link"]),

        # --- Registro miembro nuevo: 3 ramas (existe / uni KO / OK) ---
        _rel("dat_mbro_nuevo", "registrar mbro", stereotypes=["submit"]),
        _rel("registrar mbro", "mensaje mbro existe", stereotypes=["build"]),
        _rel("registrar mbro", "mensaje_uni_incorrecta", stereotypes=["build"]),
        _rel("registrar mbro", "mostrar user clave mbro", stereotypes=["build"]),
        _rel("mostrar user clave mbro", "intro_user_clave_mbro", stereotypes=["link"]),

        # --- Listado tabla referencias del miembro ---
        _rel("Consultar Ref Tabal Mbro", "mostrar listado ref Tabla Mbro", stereotypes=["build"]),

        # Fix E2E #5: <<página cte>> mostrar_listado *-- datos_X (rombo negro)
        _rel("mostrar listado ref Tabla Mbro", "datos referencia Tabla Mbro",
             aggregation_kind="Composited", aggregation_end="from"),

        _rel("mostrar listado ref Tabla Mbro", "Menu Opc Tabla Mbros", stereotypes=["link"]),

        # --- Alta referencia: link parameter ref_baja del Menu hacia consulta baja ---
        _rel("Menu Opc Tabla Mbros", "Consultar Ref Baja", name="ref_baja",
             association_class="ref_baja"),

        # --- Alta referencia: navegar BD de la uni ---
        _rel("Menu Opc Tabla Mbros", "consultar bd Uni Mbro", stereotypes=["link"]),
        _rel("consultar bd Uni Mbro", "mostrar listado bd uni mbro", stereotypes=["build"]),

        # Composited: mostrar_listado_bd_uni *-- datos_bd_uni
        _rel("mostrar listado bd uni mbro", "datos bd uni mbro",
             aggregation_kind="Composited", aggregation_end="from"),

        # --- Selección BD: link parameter "bd uni mbro" ---
        _rel("mostrar listado bd uni mbro", "consultar ref bd uni mbro", stereotypes=["link"],
             name="bd uni mbro", association_class="bd uni mbro"),
        _rel("consultar ref bd uni mbro", "mostrar listado ref  bd uni mbro", stereotypes=["build"]),

        # Composited: mostrar_listado_ref_bd_uni *-- dato_ref_bd_uni
        _rel("mostrar listado ref  bd uni mbro", "dato ref bd uni mbro",
             aggregation_kind="Composited", aggregation_end="from"),

        # --- Selección referencia para ALTA: link parameter "ref_alta Tabla" ---
        _rel("mostrar listado ref  bd uni mbro", "registrar ref alta tabla Ref Mbro",
             stereotypes=["link"], name="ref_alta Tabla", association_class="ref_alta Tabla"),

        # --- BAJA: flujo Consultar Ref Baja → mostrar ref baja Tabla → confirmar baja → eliminar ---
        _rel("Consultar Ref Baja", "mostrar ref baja Tabla", stereotypes=["build"]),

        # Fix E2E #4: mostrar_ref_baja_Tabla o-- confirmar_baja (rombo blanco - es formulario)
        _rel("mostrar ref baja Tabla", "confirmar baja",
             aggregation_kind="Shared", aggregation_end="from"),

        _rel("confirmar baja", "eliminarRef Tabla", stereotypes=["submit"]),
    ]
    _apply_vl_navigability(relationships)  # Patch #11.5
    return _spec("vista LÓGICO Gestión TablaREfMbro", "logical_wae", classes, relationships, statement_path, profile)


def _component_spec(statement_path: str | Path, profile: dict[str, Any]) -> dict[str, Any]:
    classes = [
        _class("Menu Entrada Mbro", stereotypes=["página cte"]),
        _class("menu_emtrada_mbro.html", stereotypes=["página estática"]),
        _class("intro_user_clave_mbro", stereotypes=["formulario HTML"], attrs=["user_mbro", "clave_mbro"]),
        _class("form_user_clave_mbro.html", stereotypes=["página estática"]),
        _class("validar mbro", stereotypes=["página servidor"]),
        _class("validar_mbro.php", stereotypes=["página dinámica"]),
        _class("dat_mbro_nuevo", stereotypes=["formulario HTML"], attrs=["NIF_mbro", "nom_mbro", "email_mbro", "clave_uni_mbro"]),
        _class("form_mbro_nuevo.html", stereotypes=["página estática"]),
        _class("registrar mbro", stereotypes=["página servidor"]),
        _class("alta_mbro.php", stereotypes=["página dinámica"]),
        _class("Menu Opc Tabla Mbros", stereotypes=["página cte"]),
        _class("Consultar Ref Tabal Mbro", stereotypes=["página servidor"]),
        _class("consulta_tablaREf_mbro.php", stereotypes=["página dinámica"]),
        _class("listado Ref Tabla Mbro.html", stereotypes=["página estática"]),
        _class("consultar bd Uni Mbro", stereotypes=["página servidor"]),
        _class("consultar_bd_uni_mbro.php", stereotypes=["página dinámica"]),
        _class("consultar ref bd uni mbro", stereotypes=["página servidor"]),
        _class("consultar_ref_bd_uni_mbro.php", stereotypes=["página dinámica"]),
        _class("Consultar Ref Baja", stereotypes=["página servidor"]),
        _class("consulta_ref_bajaTablaMbro.php", stereotypes=["página dinámica"]),
        _class("eliminarRef Tabla", stereotypes=["página servidor"]),
        _class("eliminar_ref_bajaTabla.php", stereotypes=["página dinámica"]),
        _class("registrar ref alta tabla Ref Mbro", stereotypes=["página servidor"]),
        _class("alta_ref_tablaMbro.php", stereotypes=["página dinámica"]),
        _class("mensaje_uni_incorrecta", stereotypes=["página cte"]),
        _class("mensaje mbro existe", stereotypes=["página cte"]),
        _class("datos bd uni mbro", stereotypes=["página cte"], attrs=["id_bd", "nom_bd", "tema"]),
        _class("dato ref bd uni mbro", stereotypes=["página cte"], attrs=["id_ref", "título_ref", "autor_ref", "resumen"]),
        _class("confirmar baja", stereotypes=["página cte"]),
    ]
    relationships = [
        _rel("Menu Entrada Mbro", "menu_emtrada_mbro.html", type_="dependency"),
        _rel("intro_user_clave_mbro", "form_user_clave_mbro.html", type_="dependency"),
        _rel("validar mbro", "validar_mbro.php", type_="dependency"),
        _rel("dat_mbro_nuevo", "form_mbro_nuevo.html", type_="dependency"),
        _rel("registrar mbro", "alta_mbro.php", type_="dependency"),
        _rel("Consultar Ref Tabal Mbro", "consulta_tablaREf_mbro.php", type_="dependency"),
        _rel("consultar bd Uni Mbro", "consultar_bd_uni_mbro.php", type_="dependency"),
        _rel("consultar ref bd uni mbro", "consultar_ref_bd_uni_mbro.php", type_="dependency"),
        _rel("Consultar Ref Baja", "consulta_ref_bajaTablaMbro.php", type_="dependency"),
        _rel("eliminarRef Tabla", "eliminar_ref_bajaTabla.php", type_="dependency"),
        _rel("registrar ref alta tabla Ref Mbro", "alta_ref_tablaMbro.php", type_="dependency"),
        _rel("menu_emtrada_mbro.html", "form_user_clave_mbro.html", stereotypes=["link"]),
        _rel("form_user_clave_mbro.html", "validar_mbro.php", stereotypes=["submit"]),
        _rel("validar_mbro.php", "form_mbro_nuevo.html", stereotypes=["build"], name="[mbro NO registrado]"),
        _rel("validar_mbro.php", "listado Ref Tabla Mbro.html", stereotypes=["build"], name="[mbro registrado]"),
        _rel("form_mbro_nuevo.html", "alta_mbro.php", stereotypes=["submit"]),
        _rel("alta_mbro.php", "mensaje mbro existe", stereotypes=["build"]),
        _rel("alta_mbro.php", "mensaje_uni_incorrecta", stereotypes=["build"]),
        _rel("alta_mbro.php", "listado Ref Tabla Mbro.html", stereotypes=["link"]),
        _rel("listado Ref Tabla Mbro.html", "consulta_tablaREf_mbro.php", stereotypes=["link"]),
        _rel("listado Ref Tabla Mbro.html", "consultar_bd_uni_mbro.php", stereotypes=["link"], name="[añadir RefTablaMbro]"),
        _rel("consultar_bd_uni_mbro.php", "datos bd uni mbro", stereotypes=["build"]),
        _rel("datos bd uni mbro", "consultar_ref_bd_uni_mbro.php", stereotypes=["link"]),
        _rel("consultar_ref_bd_uni_mbro.php", "dato ref bd uni mbro", stereotypes=["build"]),
        _rel("dato ref bd uni mbro", "alta_ref_tablaMbro.php", stereotypes=["link"]),
        _rel("alta_ref_tablaMbro.php", "listado Ref Tabla Mbro.html", stereotypes=["link"]),
        _rel("listado Ref Tabla Mbro.html", "consulta_ref_bajaTablaMbro.php", stereotypes=["link"], name="[eliminar RefTablaMbro]"),
        _rel("consulta_ref_bajaTablaMbro.php", "confirmar baja", stereotypes=["build"]),
        _rel("confirmar baja", "eliminar_ref_bajaTabla.php", stereotypes=["submit"]),
        _rel("eliminar_ref_bajaTabla.php", "listado Ref Tabla Mbro.html", stereotypes=["link"]),
    ]
    return _spec("Vista componentes gest tabla Ref Mbro", "component_wae", classes, relationships, statement_path, profile)


def _spec(
    name: str,
    diagram_kind: str,
    classes: list[dict[str, Any]],
    relationships: list[dict[str, Any]],
    statement_path: str | Path,
    profile: dict[str, Any],
    documentation: str = "",
) -> dict[str, Any]:
    _apply_positions(classes, name, diagram_kind)
    _apply_relationship_waypoints(classes, relationships, name, diagram_kind)
    class_ids = {cls["name"]: cls["id"] for cls in classes}
    for index, relationship in enumerate(relationships, start=1):
        relationship["id"] = f"rel_{_slug(relationship['from'])}_{_slug(relationship['to'])}_{index}"
        relationship["from"] = class_ids[relationship.pop("from")]
        relationship["to"] = class_ids[relationship.pop("to")]
        if relationship.get("association_class"):
            relationship["association_class"] = class_ids.get(relationship["association_class"], relationship["association_class"])

    spec = {
        "id": new_id("iweb_spec"),
        "created_at": utc_now(),
        "diagram": {
            "name": name,
            "diagram_kind": diagram_kind,
            "language": "es",
            "style_profile_id": profile.get("id", IWEB_PROFILE_ID),
            "layout": "manual",
            "documentation": documentation,
            "exam_mode": True,
        },
        "classes": classes,
        "relationships": relationships,
        "traceability": _traceability(statement_path, name, diagram_kind, classes, relationships),
        "validation": {"errors": [], "warnings": [], "inferred_decisions": []},
    }
    audit = audit_exam_associations(spec)
    if audit.get("status") != "not_applicable":
        spec["exam_association_audit"] = audit
    if name == "BD WEB BICICLETAS":
        spec["diagram"]["layout_strategy"] = "exam_hub_spoke"
    elif name == "Vista Lógica Inicio Préstamo Bicicleta":
        spec["diagram"]["layout_strategy"] = "exam_process_bands"
    return spec


# Patch #5 (2026-04-29): vocabulario WAE alineado con
# estilo AFG. Reemplazos aplicados:
#   "página cliente" → "página cte" (estereotipo canónico)
#   "forward" → "link" (forward no aparece en corpus AFG)
# Trazabilidad granular: ver git diff vs backup en
# _backup_pre_8bugs_20260429T151731Z/
def _class(
    name: str,
    *,
    stereotypes: list[str] | None = None,
    attrs: list[str] | None = None,
    ops: list[str] | None = None,
    key_roles: dict[str, str] | None = None,
    show_operations: bool = False,
) -> dict[str, Any]:
    key_roles = key_roles or {}
    return {
        "id": f"cls_{_slug(name)}",
        "name": name,
        "type": "class",
        "stereotypes": stereotypes or [],
        "fill_color": CLASS_FILL_COLOR,
        "show_operations": show_operations,
        "attributes": [_attribute(attr, key_roles.get(attr, "none")) for attr in attrs or []],
        "operations": [{"name": op, "visibility": "+"} for op in ops or []],
    }


def _db_class(
    name: str,
    attrs: list[str],
    extra_ops: list[str] | None = None,
    keys: dict[str, str] | None = None,
) -> dict[str, Any]:
    # En modo examen se conservan getters/setters en el modelo nativo para que
    # el proyecto sea completo, pero el plugin los oculta visualmente. En la
    # corrección de la profesora pesa más que clases, atributos, claves,
    # asociaciones y multiplicidades queden legibles.
    return _class(
        name,
        attrs=attrs,
        ops=_getter_setter_ops(attrs) + (extra_ops or []),
        key_roles=keys or {},
        show_operations=False,
    )


def _attribute(name: str, key_role: str = "none") -> dict[str, Any]:
    attr: dict[str, Any] = {"name": name, "visibility": "-", "key_role": key_role}
    if key_role in {"primary", "primary_foreign"}:
        attr["background"] = PK_BACKGROUND
    if key_role in {"foreign", "primary_foreign"}:
        attr["foreground"] = FK_FOREGROUND
    return attr


def _getter_setter_ops(attrs: list[str]) -> list[str]:
    operations: list[str] = []
    for attr in attrs:
        suffix = attr[:1].upper() + attr[1:]
        operations.extend([f"get{suffix}", f"set{suffix}"])
    return operations


def _rel(
    from_name: str,
    to_name: str,
    *,
    type_: str = "association",
    name: str = "",
    stereotypes: list[str] | None = None,
    from_multiplicity: str = "",
    to_multiplicity: str = "",
    association_class: str = "",
    from_navigability: str = "",
    to_navigability: str = "",
    aggregation_kind: str = "",
    aggregation_end: str = "",
    show_navigation_arrows: bool | None = None,
) -> dict[str, Any]:
    rel: dict[str, Any] = {
        "type": type_,
        "from": from_name,
        "to": to_name,
        "name": name,
        "stereotypes": stereotypes or [],
    }
    if from_multiplicity:
        rel["from_multiplicity"] = from_multiplicity
    if to_multiplicity:
        rel["to_multiplicity"] = to_multiplicity
    if association_class:
        rel["association_class"] = association_class
    # Patch #11.5 (2026-04-29): el branch automatico que en #11.2 asignaba
    # from_navigability="navigable" cuando habia stereotype WAE
    # (link/submit/build) se sustituye por una regla aplicada en cada
    # spec constructor del diagrama VL via _apply_vl_navigability(rels).
    # El criterio nuevo es: "rel del diagrama VL sin aggregation_kind ni
    # navegabilidad explicita" → from_navigability="navigable". Asi cubrimos:
    #   - rels con stereotype WAE direccional (caso #11.2 original)
    #   - rels sin stereotype pero direccionales (5/35 del canonico AFG)
    #   - composiciones/agregaciones (6/35) → tienen aggregation_kind, NO
    #     reciben flecha (rombo en role B + sin flecha)
    # BD spec (sin stereotypes ni aggregation) sigue con ambos vacios →
    # Patch #9 Java branch oculta flechas.
    if from_navigability:
        rel["from_navigability"] = from_navigability
    if to_navigability:
        rel["to_navigability"] = to_navigability
    if aggregation_kind:
        rel["aggregation_kind"] = aggregation_kind
    if aggregation_end:
        rel["aggregation_end"] = aggregation_end
    if show_navigation_arrows is not None:
        rel["show_navigation_arrows"] = show_navigation_arrows
    return rel


def _apply_vl_navigability(relationships: list[dict[str, Any]]) -> None:
    """
    Patch #11.5 (2026-04-29): aplica navegabilidad a las relaciones de un
    diagrama Vista Lógica WAE siguiendo el criterio canónico AFG verificado
    sobre `ref_profesora-ej_resuelto.vpp` (35 rels analizadas):
      - 19/35 con flecha solo en role B → archivo from_navigability='navigable',
        to_navigability=''. Cubre rels con stereotype <<link>>/<<submit>>/<<build>>
        y también las 5 rels canónicas sin stereotype pero direccionales.
      - 16/35 sin flecha. Incluye composiciones/agregaciones (con
        aggregation_kind=66 shared o 67 composite), las del diagrama BD si
        se procesaran aquí, y 2 inconsistencias canónicas.
    Criterio aplicado: si la rel NO tiene aggregation_kind ni from/to_navigability
    explícitos, asignamos from_navigability='navigable'. Esto respeta cualquier
    valor que el caller haya pasado de forma explícita.
    Solo se llama desde los logical_spec constructors (NO desde _database_spec
    ni _navigation_spec).
    """
    for rel in relationships:
        if rel.get("aggregation_kind"):
            continue
        if not rel.get("from_navigability") and not rel.get("to_navigability"):
            rel["from_navigability"] = "navigable"
        # El plugin fuerza esta flag visual y el post-fix SQLite la usa para
        # persistir navegabilidad cuando Visual Paradigm CLI no marca dirty el
        # AssociationEnd. En Desktop sigue siendo un conector nativo editable.
        rel.setdefault("show_navigation_arrows", True)


def _apply_positions(classes: list[dict[str, Any]], diagram_name: str = "", diagram_kind: str = "") -> None:
    """
    PATCH #2 (2026-04-29): layout que se aproxima al canónico AFG en
    `Gestion_BDBIblio (2).vpp` (BD: W:146-189 avg 166, H:55-110 avg 82,
    X spans 4..802 sobre 3 columnas dispersas, Y spans 7..440 sobre 3 filas).

    Cambios respecto al layout antiguo (grid 4×N, cajas 220×120):
    - Cajas iniciales más pequeñas (170×85), dentro de los umbrales
      W∈[140,200] y H∈[50,120] del checkpoint cuantitativo.
    - 3 columnas si N ≤ 10 (típico BD), 5 si N > 10 (típico Vista Lógica),
      replicando la disposición observada en el canónico.
    - Pasos horizontal y vertical más amplios para evitar el solape que
      provocaba el grid rígido 250×165.
    - El tamaño final lo ajustará el plugin con setRequestFitSize(true)
      (Patch #3), así que W/H aquí sólo son "hint" inicial.
    """
    n = len(classes)
    if n == 0:
        return
    if diagram_name == "BD WEB BICICLETAS":
        _apply_named_positions(
            classes,
            {
                "Usuario": (260, 80, 185, 110),
                "Tarifa": (1060, 80, 185, 110),
                "Estacion": (90, 350, 195, 115),
                "Bicicleta": (410, 350, 195, 115),
                "Prestamo": (730, 350, 210, 140),
                "Pago": (1060, 350, 195, 115),
                "Operario": (90, 670, 205, 115),
                "Mantenimiento": (410, 670, 205, 115),
                "Incidencia": (730, 670, 230, 150),
            },
        )
        return
    if diagram_name == "Vista Lógica Inicio Préstamo Bicicleta":
        _apply_named_positions(
            classes,
            {
                "Menu Entrada Usuario": (560, 30, 170, 70),
                "usuario existente": (220, 150, 170, 65),
                "datos acceso usuario": (220, 270, 180, 80),
                "validar usuario": (220, 410, 180, 65),
                "mensaje usuario no registrado": (20, 520, 210, 65),
                "mensaje usuario suspendido": (250, 540, 210, 65),
                "usuario nuevo": (900, 150, 170, 65),
                "datos alta usuario": (890, 270, 205, 95),
                "registrar usuario": (900, 410, 180, 65),
                "mensaje usuario existe": (1110, 520, 190, 65),
                "Menu Prestamo Bicicleta": (560, 620, 190, 70),
                "seleccion estacion bicicleta": (190, 780, 215, 80),
                "filtro disponibilidad estacion": (850, 780, 215, 80),
                "consultar disponibilidad estaciones": (850, 930, 230, 65),
                "mostrar listado estaciones": (850, 1080, 230, 100),
                "datos estacion disponible": (610, 1210, 210, 85),
                "estacion seleccionada": (1110, 1210, 190, 75),
                "consultar bicicletas estacion": (850, 1340, 225, 65),
                "mostrar listado bicicletas": (850, 1490, 225, 85),
                "datos bicicleta disponible": (610, 1620, 215, 80),
                "preparar inicio prestamo": (850, 1640, 225, 65),
                "inicio prestamo": (850, 1760, 190, 70),
                "datos inicio prestamo": (1080, 1760, 225, 85),
                "validar inicio prestamo": (560, 1760, 205, 70),
                "mensaje prestamo activo existente": (270, 1900, 230, 70),
                "mensaje bicicleta no disponible": (540, 1900, 230, 70),
                "registrar prestamo": (850, 1900, 190, 70),
                "confirmacion inicio prestamo": (850, 2040, 230, 90),
            },
        )
        return
    box_w, box_h = 170, 85
    if n <= 10:
        # BD canónico: 3 columnas, X spans 4..802, Y spans 7..440.
        # step_x=370, origin_x=10 → cols a {10, 380, 750} (max diff vs 802 = 52 < 80).
        # step_y=200, origin_y=20 → rows a {20, 220, 420} (max diff vs 440 = 20 < 60).
        columns, step_x, step_y, origin_x, origin_y = 3, 370, 200, 10, 20
    else:
        # Vista Lógica: 5 columnas, máximos similares pero más densos por filas.
        columns, step_x, step_y, origin_x, origin_y = 5, 230, 180, 10, 20
    for index, cls in enumerate(classes):
        col = index % columns
        row = index // columns
        cls["position"] = {
            "x": origin_x + col * step_x,
            "y": origin_y + row * step_y,
            "width": box_w,
            "height": box_h,
        }


def _apply_named_positions(classes: list[dict[str, Any]], positions: dict[str, tuple[int, int, int, int]]) -> None:
    for cls in classes:
        x, y, width, height = positions.get(cls["name"], (80, 80, 180, 85))
        cls["position"] = {"x": x, "y": y, "width": width, "height": height}


def _apply_relationship_waypoints(
    classes: list[dict[str, Any]],
    relationships: list[dict[str, Any]],
    diagram_name: str,
    diagram_kind: str,
) -> None:
    if diagram_name not in {"BD WEB BICICLETAS", "Vista Lógica Inicio Préstamo Bicicleta"}:
        return
    positions = {cls["name"]: cls.get("position", {}) for cls in classes}
    duplicate_counts: dict[tuple[str, str], int] = {}
    for rel in relationships:
        from_name = rel.get("from", "")
        to_name = rel.get("to", "")
        pair = (from_name, to_name)
        duplicate_index = duplicate_counts.get(pair, 0)
        duplicate_counts[pair] = duplicate_index + 1
        waypoints = _orthogonal_waypoints(positions.get(from_name, {}), positions.get(to_name, {}), duplicate_index)
        if waypoints:
            rel["waypoints"] = waypoints


def _orthogonal_waypoints(
    from_position: dict[str, int],
    to_position: dict[str, int],
    duplicate_index: int = 0,
) -> list[dict[str, int]]:
    if not from_position or not to_position:
        return []
    from_cx = int(from_position.get("x", 0) + from_position.get("width", 0) / 2)
    from_cy = int(from_position.get("y", 0) + from_position.get("height", 0) / 2)
    to_cx = int(to_position.get("x", 0) + to_position.get("width", 0) / 2)
    to_cy = int(to_position.get("y", 0) + to_position.get("height", 0) / 2)
    offset = 0
    if duplicate_index:
        offset = 44 if duplicate_index % 2 else -44
    if abs(from_cx - to_cx) < 24 or abs(from_cy - to_cy) < 24:
        return [{"x": int((from_cx + to_cx) / 2), "y": int((from_cy + to_cy) / 2) + offset}]
    elbow_x = to_cx
    elbow_y = from_cy + offset
    return [{"x": elbow_x, "y": elbow_y}, {"x": elbow_x, "y": to_cy}]


def _traceability(
    statement_path: str | Path,
    diagram_name: str,
    diagram_kind: str,
    classes: list[dict[str, Any]],
    relationships: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    source = _source_ref(statement_path)
    page = {"database": 1, "navigation": 2, "logical_wae": 3, "component_wae": 3}.get(diagram_kind, 1)
    trace: list[dict[str, Any]] = []
    for cls in classes:
        trace.append(
            {
                "element_id": cls["id"],
                "source": source,
                "page": page,
                "quote": _quote_for_kind(diagram_kind, diagram_name),
                "example_vpp": REFERENCE_VPP,
                "rationale": f"Elemento reproducido/adaptado al diagrama {diagram_name} siguiendo el ejemplo resuelto de la profesora.",
            }
        )
    for rel in relationships:
        confidence = "high" if rel.get("stereotypes") or rel.get("name") or diagram_kind == "database" else "medium"
        trace.append(
            {
                "element_id": rel["id"],
                "source": source,
                "page": page,
                "quote": _quote_for_kind(diagram_kind, diagram_name),
                "example_vpp": REFERENCE_VPP,
                "confidence": confidence,
                "rationale": "Relacion inferida desde requisitos del enunciado y patron equivalente en el .vpp resuelto.",
            }
        )
    return trace


def _source_ref(statement_source: str | Path) -> str:
    raw = str(statement_source)
    if "://" in raw:
        return raw
    return str(Path(raw).expanduser().resolve())


def _quote_for_kind(diagram_kind: str, diagram_name: str = "") -> str:
    if "BICICLETAS" in diagram_name.upper():
        if diagram_kind == "database":
            return "estaciones, bicicletas, operarios, usuarios, tarifas, prestamos, pagos, mantenimientos e incidencias"
        if diagram_kind == "logical_wae":
            return "el usuario se valida, puede darse de alta, consulta disponibilidad, selecciona estacion y bicicleta, y se registra el inicio del prestamo"
    if "MYSPORT" in diagram_name.upper():
        if diagram_kind == "database":
            return "salas, entrenadores, actividades, tarifas, socios, calendario semanal anual, inscripciones y recibos mensuales"
        if diagram_kind == "logical_wae":
            return "el socio se valida, filtra fecha/actividad, selecciona una actividad con disponibilidad y recibe confirmacion por correo"
    if diagram_kind == "database":
        return "contratos de universidades, miembros registrados, referencias bibliograficas, facturacion mensual"
    if diagram_kind == "navigation":
        return "gestion de la tabla de referencias de un miembro registrado"
    if diagram_kind == "logical_wae":
        return "vista logica web con paginas cliente, formularios HTML y paginas servidor"
    if diagram_kind == "component_wae":
        return "vista de componentes con paginas estaticas y dinamicas"
    return "requisitos del enunciado"


def _is_bdbol_statement(path: str | Path, text: str) -> bool:
    haystack = f"{Path(path).name} {text}".lower()
    return any(
        marker in haystack
        for marker in (
            "bd_bibloograficas",
            "bdbol",
            "bibliograficas online",
            "bibliográficas online",
            "referencias bibliograficas",
            "referencias bibliográficas",
            "universidades",
        )
    )


def _is_mysport_statement(path: str | Path, text: str) -> bool:
    haystack = _normalize_for_detection(f"{path} {text}")
    markers = (
        "web mysport",
        "centro deportivo",
        "socio",
        "actividad",
        "entrenador",
        "sala",
        "inscripcion",
        "reserva",
        "recibo",
    )
    return "mysport" in haystack or sum(1 for marker in markers if marker in haystack) >= 4


def _is_healthtrack_statement(path: str | Path, text: str) -> bool:
    haystack = _normalize_for_detection(f"{path} {text}")
    markers = ("healthtrack", "paciente", "medico", "cita", "especialidad", "reservar cita")
    return "healthtrack" in haystack or sum(1 for marker in markers if marker in haystack) >= 4


def _is_bike_loan_statement(path: str | Path, text: str) -> bool:
    haystack = _normalize_for_detection(f"{path} {text}")
    markers = (
        "ayuntamiento",
        "bicicletas electricas",
        "estaciones",
        "operarios",
        "prestamo",
        "incidencia",
        "tarifa",
        "movilidad sostenible",
    )
    return sum(1 for marker in markers if marker in haystack) >= 5


def _normalize_for_detection(value: str) -> str:
    text = unicodedata.normalize("NFKD", value.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip()


def _slug(value: str) -> str:
    text = unicodedata.normalize("NFKD", value.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return text or "item"
