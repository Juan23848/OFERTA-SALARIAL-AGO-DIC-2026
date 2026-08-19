from __future__ import annotations

from configuracion import (
    MONTO_FOID_CARGO_SIMPLE,
    MONTO_MATERIAL_DIDACTICO_CARGO_SIMPLE,
    TASA_FUNCION_DOCENTE,
    TASA_TRANSFORMACION_EDUCATIVA,
    VALORES_INDICE_REFERENCIA,
)
from salario import calcular_salario


VALOR_INDICE_BASE_ACTUAL = VALORES_INDICE_REFERENCIA["Julio 2026 Decreto 1059/26"]
TASA_FUNCION_DOCENTE_PROPUESTA = 2.39
MONTO_FOID_PROPUESTA = 100000.00


def valor_indice_con_aumentos(*aumentos: float) -> float:
    valor = float(VALOR_INDICE_BASE_ACTUAL)
    for aumento in aumentos:
        valor *= 1 + float(aumento)
    return valor


ESCENARIOS = [
    {
        "clave": "actual",
        "mes_cobro": "Actual vigente",
        "haber_liquidado": "Situación actual",
        "valor_indice": VALOR_INDICE_BASE_ACTUAL,
        "tasa_funcion_docente": TASA_FUNCION_DOCENTE,
        "tasa_transformacion_educativa": TASA_TRANSFORMACION_EDUCATIVA,
        "monto_foid_cargo_simple": MONTO_FOID_CARGO_SIMPLE,
        "monto_material_didactico_cargo_simple": MONTO_MATERIAL_DIDACTICO_CARGO_SIMPLE,
        "detalle": "Base vigente antes de aplicar la nueva acta paritaria.",
        "restitucion_descuentos": "No se incorpora reintegro.",
    },
    {
        "clave": "septiembre",
        "mes_cobro": "Septiembre",
        "haber_liquidado": "Haberes de agosto 2026",
        "valor_indice": VALOR_INDICE_BASE_ACTUAL,
        "tasa_funcion_docente": TASA_FUNCION_DOCENTE,
        "tasa_transformacion_educativa": TASA_TRANSFORMACION_EDUCATIVA,
        "monto_foid_cargo_simple": MONTO_FOID_PROPUESTA,
        "monto_material_didactico_cargo_simple": MONTO_MATERIAL_DIDACTICO_CARGO_SIMPLE,
        "detalle": "FOID elevado a $100.000 por cargo simple equivalente.",
        "restitucion_descuentos": "El acta informa restitución del descuento de febrero 2026, si correspondiera.",
    },
    {
        "clave": "octubre",
        "mes_cobro": "Octubre",
        "haber_liquidado": "Haberes de septiembre 2026",
        "valor_indice": valor_indice_con_aumentos(0.01),
        "tasa_funcion_docente": TASA_FUNCION_DOCENTE_PROPUESTA,
        "tasa_transformacion_educativa": TASA_TRANSFORMACION_EDUCATIVA,
        "monto_foid_cargo_simple": MONTO_FOID_PROPUESTA,
        "monto_material_didactico_cargo_simple": MONTO_MATERIAL_DIDACTICO_CARGO_SIMPLE,
        "detalle": "Valor índice +1%, Función Docente 239% y FOID a $100.000.",
        "restitucion_descuentos": "El acta informa restitución del descuento de marzo 2026, si correspondiera.",
    },
    {
        "clave": "noviembre",
        "mes_cobro": "Noviembre",
        "haber_liquidado": "Haberes de octubre 2026",
        "valor_indice": valor_indice_con_aumentos(0.01, 0.01),
        "tasa_funcion_docente": TASA_FUNCION_DOCENTE_PROPUESTA,
        "tasa_transformacion_educativa": TASA_TRANSFORMACION_EDUCATIVA,
        "monto_foid_cargo_simple": MONTO_FOID_PROPUESTA,
        "monto_material_didactico_cargo_simple": MONTO_MATERIAL_DIDACTICO_CARGO_SIMPLE,
        "detalle": "Segundo 1% acumulado sobre valor índice, Función Docente 239% y FOID a $100.000.",
        "restitucion_descuentos": "El acta informa restitución del descuento de abril 2026, si correspondiera.",
    },
    {
        "clave": "diciembre",
        "mes_cobro": "Diciembre",
        "haber_liquidado": "Haberes de noviembre 2026",
        "valor_indice": valor_indice_con_aumentos(0.01, 0.01, 0.01),
        "tasa_funcion_docente": TASA_FUNCION_DOCENTE_PROPUESTA,
        "tasa_transformacion_educativa": TASA_TRANSFORMACION_EDUCATIVA,
        "monto_foid_cargo_simple": MONTO_FOID_PROPUESTA,
        "monto_material_didactico_cargo_simple": MONTO_MATERIAL_DIDACTICO_CARGO_SIMPLE,
        "detalle": "Tercer 1% acumulado sobre valor índice, Función Docente 239% y FOID a $100.000.",
        "restitucion_descuentos": "El acta informa restitución del descuento de mayo 2026, si correspondiera.",
    },
]


CRONOGRAMA_RESTITUCION_DESCUENTOS = [
    {"mes_reintegro": "Agosto 2026", "descuento_restituido": "Enero 2026"},
    {"mes_reintegro": "Septiembre 2026", "descuento_restituido": "Febrero 2026"},
    {"mes_reintegro": "Octubre 2026", "descuento_restituido": "Marzo 2026"},
    {"mes_reintegro": "Noviembre 2026", "descuento_restituido": "Abril 2026"},
    {"mes_reintegro": "Diciembre 2026", "descuento_restituido": "Mayo 2026"},
    {"mes_reintegro": "Enero 2027", "descuento_restituido": "Junio 2026"},
    {"mes_reintegro": "Febrero 2027", "descuento_restituido": "Julio 2026"},
]


def calcular_escenario(
    cargos_seleccionados: list[dict],
    anios_antiguedad: int,
    tasa_zona: float,
    sindicatos: list[str] | None,
    escenario: dict,
) -> dict:
    return calcular_salario(
        cargos_seleccionados=cargos_seleccionados,
        valor_indice=escenario["valor_indice"],
        anios_antiguedad=anios_antiguedad,
        tasa_zona=tasa_zona,
        tasa_funcion_docente=escenario["tasa_funcion_docente"],
        tasa_transformacion_educativa=escenario["tasa_transformacion_educativa"],
        monto_foid_cargo_simple=escenario["monto_foid_cargo_simple"],
        monto_material_didactico_cargo_simple=escenario[
            "monto_material_didactico_cargo_simple"
        ],
        incluir_no_remunerativos_automaticos=True,
        incluir_asignacion_hora_catedra=True,
        sindicatos=sindicatos,
    )


def calcular_proyecciones(
    cargos_seleccionados: list[dict],
    anios_antiguedad: int,
    tasa_zona: float,
    sindicatos: list[str] | None,
) -> list[dict]:
    proyecciones = []
    for escenario in ESCENARIOS:
        proyecciones.append(
            {
                "escenario": escenario,
                "calculo": calcular_escenario(
                    cargos_seleccionados=cargos_seleccionados,
                    anios_antiguedad=anios_antiguedad,
                    tasa_zona=tasa_zona,
                    sindicatos=sindicatos,
                    escenario=escenario,
                ),
            }
        )
    return proyecciones
