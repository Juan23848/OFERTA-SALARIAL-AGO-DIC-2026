from __future__ import annotations

import base64
from pathlib import Path

import pandas as pd
import streamlit as st

from acumulacion import evaluar_acumulacion
from cargos import (
    ajustar_bonificacion_docente_por_ubicacion,
    cargar_cargos_desde_xlsx,
    etiqueta_cargo,
)
from configuracion import DETALLE_ZONAS_REFERENCIA, ZONAS_REFERENCIA
from descuentos import SINDICATOS
from formato import moneda, porcentaje
from oferta_paritaria import (
    CRONOGRAMA_RESTITUCION_DESCUENTOS,
    ESCENARIOS,
    calcular_proyecciones,
)


st.set_page_config(
    page_title="Comparador propuesta salarial AMET TDF",
    page_icon="AMET",
    layout="wide",
)


def _imagen_base64(ruta: str) -> str:
    archivo = Path(__file__).with_name(ruta)
    if not archivo.exists():
        return ""
    return base64.b64encode(archivo.read_bytes()).decode("ascii")


def _css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --amet-blue: #0617ff;
            --amet-navy: #001f63;
            --amet-cyan: #12c7c5;
            --amet-soft: #eef7ff;
            --amet-line: rgba(0, 85, 255, 0.18);
        }
        .block-container {
            max-width: 1220px;
            padding-top: 1.6rem;
            padding-bottom: 3rem;
        }
        .hero {
            display: flex;
            align-items: center;
            gap: 2.4rem;
            padding: 2rem 2.4rem;
            border-radius: 18px;
            background:
                radial-gradient(circle at 96% 12%, rgba(255,255,255,0.22), transparent 24%),
                linear-gradient(118deg, #0617ff 0%, #063ee6 42%, #0fa7df 72%, #18c9bd 100%);
            color: white;
            box-shadow: 0 20px 46px rgba(0, 38, 160, 0.20);
            overflow: hidden;
            margin-bottom: 1.2rem;
        }
        .hero-logo {
            width: 300px;
            max-width: 34%;
            height: auto;
            object-fit: contain;
        }
        .hero-separator {
            width: 1px;
            align-self: stretch;
            background: rgba(255, 255, 255, 0.36);
        }
        .hero-kicker {
            display: inline-flex;
            align-items: center;
            padding: 0.28rem 0.72rem;
            margin-bottom: 0.75rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.16);
            color: white;
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0;
        }
        .hero h1 {
            margin: 0;
            color: white;
            line-height: 1.03;
            font-size: 2.8rem;
            letter-spacing: 0;
        }
        .hero p {
            margin: 0.85rem 0 0;
            color: rgba(255,255,255,0.92);
            max-width: 760px;
            font-size: 1.02rem;
        }
        .panel {
            border: 1px solid var(--amet-line);
            border-radius: 14px;
            padding: 1.15rem 1.25rem;
            background: rgba(255,255,255,0.94);
            box-shadow: 0 14px 34px rgba(0, 31, 99, 0.07);
            height: 100%;
        }
        .panel h3 {
            margin: 0 0 0.55rem;
            color: var(--amet-navy);
            font-size: 1.25rem;
        }
        .small-note {
            color: #667085;
            font-size: 0.92rem;
            line-height: 1.45;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 1rem 0 1.1rem;
        }
        .summary-card {
            border: 1px solid rgba(0, 85, 255, 0.18);
            border-radius: 14px;
            padding: 1rem;
            background: linear-gradient(145deg, rgba(255,255,255,0.98), rgba(242,248,255,0.96));
        }
        .summary-card strong {
            display: block;
            color: var(--amet-navy);
            font-size: 0.88rem;
            margin-bottom: 0.45rem;
        }
        .summary-card span {
            color: #00143f;
            font-size: 1.35rem;
            font-weight: 800;
        }
        .summary-card.positive {
            border-color: rgba(18, 199, 197, 0.45);
            background: linear-gradient(145deg, rgba(237,255,251,0.98), rgba(255,255,255,0.96));
        }
        .net-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 1rem 0 1.1rem;
        }
        .net-card {
            border: 1px solid rgba(0, 85, 255, 0.18);
            border-radius: 14px;
            padding: 1rem;
            background: rgba(255,255,255,0.96);
            min-height: 132px;
            box-shadow: 0 12px 28px rgba(0, 31, 99, 0.06);
        }
        .net-card.current {
            background: linear-gradient(145deg, #ffffff, #f2f7ff);
        }
        .net-card.final {
            border-color: rgba(18, 199, 197, 0.55);
            background: linear-gradient(145deg, rgba(233,255,250,0.98), #ffffff);
        }
        .net-card strong {
            display: block;
            color: var(--amet-navy);
            font-size: 0.92rem;
            margin-bottom: 0.35rem;
        }
        .net-card span {
            display: block;
            color: #00143f;
            font-size: 1.2rem;
            font-weight: 850;
            line-height: 1.15;
        }
        .net-card small {
            display: block;
            margin-top: 0.5rem;
            color: #667085;
            font-size: 0.78rem;
            line-height: 1.35;
        }
        .acta-pill {
            display: inline-block;
            margin: 0.25rem 0.35rem 0.25rem 0;
            padding: 0.4rem 0.65rem;
            border-radius: 999px;
            background: #eef7ff;
            border: 1px solid rgba(0,85,255,0.18);
            color: #0043a8;
            font-weight: 700;
            font-size: 0.88rem;
        }
        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.94);
            border: 1px solid rgba(0,85,255,0.16);
            padding: 0.9rem 1rem;
            border-radius: 12px;
        }
        @media (max-width: 850px) {
            .hero {
                display: block;
                padding: 1.5rem;
                border-radius: 14px;
            }
            .hero-logo {
                width: 230px;
                max-width: 90%;
                margin-bottom: 1rem;
            }
            .hero-separator {
                display: none;
            }
            .hero h1 {
                font-size: 2.05rem;
            }
            .summary-grid {
                grid-template-columns: 1fr;
            }
            .net-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _hero() -> None:
    logo = _imagen_base64("logo_amet_tdf_transparente.png")
    logo_html = (
        f'<img class="hero-logo" src="data:image/png;base64,{logo}" alt="AMET TDF">'
        if logo
        else ""
    )
    st.markdown(
        f"""
        <div class="hero">
            {logo_html}
            <div class="hero-separator"></div>
            <div>
                <div class="hero-kicker">AMET REGIONAL XXIV TIERRA DEL FUEGO A.I.A.S.</div>
                <h1>Comparador de propuesta salarial</h1>
                <p>Proyección orientativa de bolsillo según el acta paritaria del 18 de agosto de 2026. Los meses se muestran por mes de cobro.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _panel_inicio() -> None:
    st.markdown(
        """
        <div class="panel">
            <h3>Datos que toma la propuesta</h3>
            <span class="acta-pill">Septiembre: FOID $100.000</span>
            <span class="acta-pill">Octubre: VI +1% y Función Docente 239%</span>
            <span class="acta-pill">Noviembre: VI +1% acumulado</span>
            <span class="acta-pill">Diciembre: VI +1% acumulado</span>
            <p class="small-note">La restitución de descuentos se muestra como información del acta y no se suma automáticamente al neto.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _armar_tabla_resultados(proyecciones: list[dict]) -> pd.DataFrame:
    neto_actual = proyecciones[0]["calculo"]["netoFinal"]
    filas = []
    for item in proyecciones:
        escenario = item["escenario"]
        calculo = item["calculo"]
        diferencia = calculo["netoFinal"] - neto_actual
        porcentaje_diferencia = diferencia / neto_actual if neto_actual else 0.0
        filas.append(
            {
                "Mes de cobro": escenario["mes_cobro"],
                "Neto estimado": moneda(calculo["netoFinal"]),
                "Diferencia vs actual": moneda(diferencia),
                "% vs actual": porcentaje(porcentaje_diferencia),
                "Bruto remunerativo": moneda(calculo["brutoRemunerativo"]),
                "Descuentos": moneda(calculo["descuentosTotales"]),
                "No remunerativos": moneda(calculo["noRemunerativos"]),
            }
        )
    return pd.DataFrame(filas)


def _armar_tabla_incrementos(proyecciones: list[dict]) -> pd.DataFrame:
    filas = []
    for item in proyecciones:
        escenario = item["escenario"]
        filas.append(
            {
                "Mes de cobro": escenario["mes_cobro"],
                "Qué se liquida": escenario["haber_liquidado"],
                "Qué cambia según el acta": escenario["detalle"],
                "Valor índice": f'{escenario["valor_indice"]:.5f}',
                "Función Docente": f'{escenario["tasa_funcion_docente"] * 100:.0f}%',
                "FOID por cargo simple": moneda(escenario["monto_foid_cargo_simple"]),
                "Restitución de descuentos": escenario["restitucion_descuentos"],
            }
        )
    return pd.DataFrame(filas)


def _resumen_superior(proyecciones: list[dict]) -> None:
    actual = proyecciones[0]["calculo"]
    tarjetas = []
    for indice, item in enumerate(proyecciones):
        escenario = item["escenario"]
        calculo = item["calculo"]
        diferencia = calculo["netoFinal"] - actual["netoFinal"]
        variacion = diferencia / actual["netoFinal"] if actual["netoFinal"] else 0.0
        clase = "current" if indice == 0 else "final" if indice == len(proyecciones) - 1 else ""
        texto_diferencia = (
            "Base actual"
            if indice == 0
            else f"{moneda(diferencia)} vs actual ({porcentaje(variacion)})"
        )
        tarjetas.append(
            f"""
            <div class="net-card {clase}">
                <strong>{escenario["mes_cobro"]}</strong>
                <span>{moneda(calculo["netoFinal"])}</span>
                <small>{texto_diferencia}</small>
            </div>
            """
        )
    st.markdown(
        f'<div class="net-grid">{"".join(tarjetas)}</div>',
        unsafe_allow_html=True,
    )


def _detalle_componentes(proyecciones: list[dict]) -> None:
    with st.expander("Ver detalle por mes"):
        for item in proyecciones:
            escenario = item["escenario"]
            calculo = item["calculo"]
            componentes = calculo["componentes"]
            st.subheader(escenario["mes_cobro"])
            filas = [
                ("Básico", componentes["basico"]),
                ("Antigüedad", componentes["antiguedad"]),
                ("Función Docente", componentes["funcionDocente"]),
                ("Bonificación Docente", componentes["bonificacionDocente"]),
                ("Adicional Jerárquico", componentes["adicionalJerarquico"]),
                ("Zona", componentes["zona"]),
                ("Transformación Educativa", componentes["transformacionEducativa"]),
                ("Asignación Hora Cátedra", calculo["asignacionHoraCatedra"]),
                ("Bruto remunerativo", calculo["brutoRemunerativo"]),
                ("Descuentos totales", calculo["descuentosTotales"]),
                ("No remunerativos", calculo["noRemunerativos"]),
                ("Neto final", calculo["netoFinal"]),
            ]
            st.dataframe(
                pd.DataFrame(
                    [{"Concepto": nombre, "Monto": moneda(monto)} for nombre, monto in filas]
                ),
                use_container_width=True,
                hide_index=True,
            )


def _cronograma_restitucion() -> None:
    with st.expander("Cronograma informativo de restitución de descuentos"):
        st.caption(
            "Estos importes no se suman automáticamente: dependen de si la persona tuvo descuento y de cuánto fue descontado."
        )
        st.dataframe(
            pd.DataFrame(CRONOGRAMA_RESTITUCION_DESCUENTOS),
            use_container_width=True,
            hide_index=True,
        )


@st.cache_data
def _cargos_disponibles() -> list[dict]:
    return cargar_cargos_desde_xlsx()


_css()
_hero()
_panel_inicio()

cargos_disponibles = _cargos_disponibles()
opciones = [etiqueta_cargo(cargo) for cargo in cargos_disponibles]
mapa_cargos = dict(zip(opciones, cargos_disponibles))
opcion_212 = next((opcion for opcion in opciones if opcion.startswith("212 -")), opciones[0])

col_izq, col_der = st.columns([0.95, 1.55], gap="large")

with col_izq:
    st.markdown("### 1. Ubicación y antigüedad")
    ubicacion = st.selectbox("Ubicación de zona", list(ZONAS_REFERENCIA.keys()))
    tasa_zona = ZONAS_REFERENCIA[ubicacion]
    st.info(f"{DETALLE_ZONAS_REFERENCIA[ubicacion]}.")
    anios_antiguedad = st.number_input(
        "Años de antigüedad reconocidos",
        min_value=0,
        max_value=50,
        value=0,
        step=1,
    )

    st.markdown("### 2. Descuento sindical")
    sindicatos = st.multiselect(
        "Sindicato/s",
        list(SINDICATOS.keys()),
        help="Seleccione hasta tres sindicatos. Si no corresponde, deje vacío.",
    )
    if len(sindicatos) > 3:
        st.warning("Para mantener el criterio habitual, se toman solo los primeros tres sindicatos seleccionados.")
        sindicatos = sindicatos[:3]

with col_der:
    st.markdown("### 3. Cargos u horas cátedra")
    cantidad_lineas = st.number_input(
        "Cantidad de cargos u horas cátedra a incorporar",
        min_value=1,
        max_value=10,
        value=1,
        step=1,
    )
    cargos_seleccionados = []
    for indice in range(int(cantidad_lineas)):
        c1, c2 = st.columns([0.78, 0.22], gap="medium")
        with c1:
            opcion = st.selectbox(
                f"Cargo / hora {indice + 1}",
                opciones,
                index=opciones.index(opcion_212),
                key=f"cargo_{indice}",
            )
        with c2:
            cantidad = st.number_input(
                "Cantidad",
                min_value=1.0,
                max_value=80.0,
                value=1.0,
                step=1.0,
                key=f"cantidad_{indice}",
            )
        cargo = ajustar_bonificacion_docente_por_ubicacion(mapa_cargos[opcion], ubicacion)
        cargo = dict(cargo)
        cargo["cantidad"] = cantidad
        cargos_seleccionados.append(cargo)

evaluacion = evaluar_acumulacion(cargos_seleccionados)
if evaluacion["estado"] == "advertencia":
    for advertencia in evaluacion["advertencias"]:
        st.warning(advertencia)
else:
    st.info("Control Ley 761: con la carga ingresada no aparece una advertencia básica de exceso. Este control es orientativo.")

proyecciones = calcular_proyecciones(
    cargos_seleccionados=cargos_seleccionados,
    anios_antiguedad=int(anios_antiguedad),
    tasa_zona=tasa_zona,
    sindicatos=sindicatos,
)

st.markdown("## Netos finales estimados")
_resumen_superior(proyecciones)

tabla = _armar_tabla_resultados(proyecciones)
st.markdown("### Meses y netos")
st.dataframe(tabla, use_container_width=True, hide_index=True)

st.markdown("### Qué se cobra o aplica en cada mes")
st.dataframe(
    _armar_tabla_incrementos(proyecciones),
    use_container_width=True,
    hide_index=True,
)

_detalle_componentes(proyecciones)
_cronograma_restitucion()

st.caption(
    "Simulación orientativa para análisis gremial. Los valores definitivos dependen de la liquidación oficial y de situaciones particulares de cada recibo."
)
