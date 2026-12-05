# -*- coding: utf-8 -*-
"""
Dashboard financiero - República Dominicana
Ejecutar con:  streamlit run dashboard.py
"""

from __future__ import annotations

from io import BytesIO

import pandas as pd
import streamlit as st

from finanzas_rd import (
    RENDIMIENTOS,
    TASAS_HIPOTECARIAS,
    TASAS_TARJETAS,
    TPM_BCRD,
    calcular_amortizacion,
    formato_rd,
    resumen_tarjeta,
    valor_futuro,
)

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard Financiero RD",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
        h1, h2, h3 {color: #123B6D;}
        div[data-testid="stMetric"] {
            background: linear-gradient(135deg, #f7f9fc 0%, #eef3f9 100%);
            border: 1px solid #d9e2ec;
            border-radius: 12px;
            padding: 10px 14px;
        }
        div[data-testid="stMetricLabel"] {font-weight: 600;}
        .small-note {font-size: 0.86rem; color: #5D6D7E;}
        .timeline-card {
            background: #f7f9fc;
            border-left: 5px solid #2E6DA4;
            border-radius: 8px;
            padding: 12px 14px;
            min-height: 145px;
        }
        .timeline-card h4 {margin-top: 0; color: #123B6D;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def obtener_amortizacion(monto: float, tasa: float, plazo: int):
    return calcular_amortizacion(monto, tasa, plazo)


def formato_tabla_moneda(df: pd.DataFrame, columnas: list[str]) -> pd.DataFrame:
    """Copia el DataFrame y deja las columnas monetarias como texto formateado."""
    salida = df.copy()
    for col in columnas:
        if col in salida.columns:
            salida[col] = salida[col].map(lambda x: f"{x:,.2f}")
    return salida


# ---------------------------------------------------------------------------
# Barra lateral
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Parámetros")
    st.caption("Ajusta los valores y el dashboard se recalcula.")

    st.subheader("🏠 Préstamo hipotecario")
    monto = st.number_input(
        "Monto del préstamo (RD$)",
        min_value=100_000,
        max_value=100_000_000,
        value=4_000_000,
        step=100_000,
        format="%d",
    )
    tasa = st.number_input(
        "Tasa anual (%)",
        min_value=0.0,
        max_value=40.0,
        value=12.15,
        step=0.01,
        format="%.2f",
    )
    plazo = st.number_input(
        "Plazo (años)",
        min_value=1,
        max_value=40,
        value=20,
        step=1,
    )

    st.divider()
    st.subheader("💳 Tarjeta de crédito")
    compra = st.number_input(
        "Compra del mes (RD$)",
        min_value=0,
        max_value=10_000_000,
        value=50_000,
        step=5_000,
        format="%d",
    )
    pago = st.number_input(
        "Pago realizado (RD$)",
        min_value=0,
        max_value=10_000_000,
        value=50_000,
        step=5_000,
        format="%d",
    )
    avance = st.number_input(
        "Avance de efectivo (RD$)",
        min_value=0,
        max_value=10_000_000,
        value=20_000,
        step=1_000,
        format="%d",
    )
    tasa_tarjeta = st.selectbox(
        "Tasa anual de la tarjeta (%)",
        [60.0, 54.0, 48.0, 45.0, 36.0, 30.0],
        index=0,
        help="En República Dominicana la tasa más común es 60% anual (5% mensual).",
    )
    comision = st.number_input(
        "Comisión por avance (%)",
        min_value=0.0,
        max_value=10.0,
        value=6.25,
        step=0.01,
        format="%.2f",
    )

    st.divider()
    st.subheader("🏛️ Inversión en bonos")
    inv_monto = st.number_input(
        "Monto a invertir (RD$)",
        min_value=0,
        max_value=100_000_000,
        value=100_000,
        step=10_000,
        format="%d",
    )
    inv_tasa = st.number_input(
        "Rendimiento anual (%)",
        min_value=0.0,
        max_value=30.0,
        value=10.0,
        step=0.1,
        format="%.2f",
    )
    inv_anios = st.number_input(
        "Plazo (años)",
        min_value=1,
        max_value=30,
        value=5,
        step=1,
    )

    st.divider()
    st.caption("Datos de referencia: diciembre 2026. Las tasas pueden cambiar; confirma con cada entidad.")

# ---------------------------------------------------------------------------
# Cálculos
# ---------------------------------------------------------------------------
df_amort, resumen = obtener_amortizacion(monto, tasa, plazo)
sim_tarjeta = resumen_tarjeta(compra, tasa_tarjeta, pago, avance, comision)
vf = valor_futuro(inv_monto, inv_tasa, inv_anios)
ganancia = vf - inv_monto

# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.title("📊 Dashboard Financiero · República Dominicana")
st.caption(
    "Préstamos hipotecarios, tarjetas de crédito y deuda pública. "
    "Datos y tasas de referencia a diciembre de 2026."
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Cuota mensual", formato_rd(resumen["cuota"]), border=True)
m2.metric("Total intereses", formato_rd(resumen["total_intereses"]), border=True)
m3.metric("Total pagado", formato_rd(resumen["total_pagado"]), border=True)
m4.metric("Saldo final", formato_rd(resumen["saldo_final"]), border=True)

tab_hip, tab_tarjeta, tab_deuda, tab_fuentes = st.tabs(
    ["🏠 Hipotecario", "💳 Tarjetas", "🏛️ Deuda pública", "📚 Fuentes"]
)

# ===========================================================================
# TAB 1 - HIPOTECARIO
# ===========================================================================
with tab_hip:
    st.subheader("Resumen del préstamo")
    c1, c2, c3 = st.columns([2.2, 1, 1])

    with c1:
        st.markdown("**Evolución del saldo**")
        st.line_chart(
            df_amort.set_index("Mes")[["Saldo inicial", "Saldo final"]],
            height=320,
            color=["#123B6D", "#C9A227"],
        )

    with c2:
        st.markdown("**Datos del ejercicio**")
        datos = pd.DataFrame(
            {
                "Concepto": [
                    "Monto",
                    "Tasa anual",
                    "Tasa mensual",
                    "Plazo",
                    "Pagos",
                    "Cuota",
                ],
                "Valor": [
                    formato_rd(monto),
                    f"{tasa:.2f}%",
                    f"{resumen['tasa_mensual_pct']:.4f}%",
                    f"{plazo} años",
                    f"{resumen['n_meses']} meses",
                    formato_rd(resumen["cuota"]),
                ],
            }
        )
        st.dataframe(datos, hide_index=True, width="stretch")

    with c3:
        st.markdown("**Composición de la cuota**")
        st.area_chart(
            df_amort.set_index("Mes")[["Intereses", "Capital amortizado"]],
            height=320,
            color=["#B03A2E", "#1F7A5C"],
        )

    st.divider()
    st.subheader("Tabla completa de amortización")
    st.caption(
        "La tabla se calcula con la fórmula de anualidad vencida. "
        "Las cifras se presentan redondeadas al centavo; la última fila cierra en RD$0.00."
    )

    columnas_moneda = ["Saldo inicial", "Cuota", "Intereses", "Capital amortizado", "Saldo final"]
    st.dataframe(
        df_amort,
        hide_index=True,
        width="stretch",
        height=430,
        column_config={
            "Mes": st.column_config.NumberColumn("Mes", format="%d"),
            "Saldo inicial": st.column_config.NumberColumn("Saldo inicial (RD$)", format="%,.2f"),
            "Cuota": st.column_config.NumberColumn("Cuota (RD$)", format="%,.2f"),
            "Intereses": st.column_config.NumberColumn("Intereses (RD$)", format="%,.2f"),
            "Capital amortizado": st.column_config.NumberColumn("Capital amortizado (RD$)", format="%,.2f"),
            "Saldo final": st.column_config.NumberColumn("Saldo final (RD$)", format="%,.2f"),
        },
    )

    b1, b2 = st.columns(2)
    with b1:
        st.download_button(
            "⬇️ Descargar tabla en CSV",
            df_amort.to_csv(index=False).encode("utf-8-sig"),
            file_name="tabla_amortizacion.csv",
            mime="text/csv",
            width="stretch",
        )
    with b2:
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df_amort.to_excel(writer, index=False, sheet_name="Amortizacion")
        st.download_button(
            "⬇️ Descargar tabla en Excel",
            buffer.getvalue(),
            file_name="tabla_amortizacion.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )

    with st.expander("Ver primeros 6 meses"):
        st.dataframe(
            df_amort.head(6),
            hide_index=True,
            width="stretch",
            column_config={
                "Saldo inicial": st.column_config.NumberColumn(format="%,.2f"),
                "Cuota": st.column_config.NumberColumn(format="%,.2f"),
                "Intereses": st.column_config.NumberColumn(format="%,.2f"),
                "Capital amortizado": st.column_config.NumberColumn(format="%,.2f"),
                "Saldo final": st.column_config.NumberColumn(format="%,.2f"),
            },
        )

    with st.expander("Ver últimos 6 meses"):
        st.dataframe(
            df_amort.tail(6),
            hide_index=True,
            width="stretch",
            column_config={
                "Saldo inicial": st.column_config.NumberColumn(format="%,.2f"),
                "Cuota": st.column_config.NumberColumn(format="%,.2f"),
                "Intereses": st.column_config.NumberColumn(format="%,.2f"),
                "Capital amortizado": st.column_config.NumberColumn(format="%,.2f"),
                "Saldo final": st.column_config.NumberColumn(format="%,.2f"),
            },
        )

    st.info(
        f"Con una tasa de {tasa:.2f}% anual, la cuota es {formato_rd(resumen['cuota'])}. "
        f"Al final del plazo habrás pagado {formato_rd(resumen['total_pagado'])}, de los cuales "
        f"{formato_rd(resumen['total_intereses'])} corresponden a intereses."
    )

# ===========================================================================
# TAB 2 - TARJETAS
# ===========================================================================
with tab_tarjeta:
    st.subheader("¿Qué es una tarjeta de crédito?")
    st.write(
        "Es una línea de crédito revolvente que el banco pone a disposición del cliente hasta "
        "un límite aprobado. Con ella se pueden hacer compras, diferir consumos o solicitar "
        "avances de efectivo. El banco emite un estado de cuenta cada mes y el cliente decide "
        "pagar el total, un pago mayor al mínimo o el pago mínimo."
    )

    st.subheader("Ciclo de facturación")
    t1, t2, t3, t4 = st.columns(4)
    with t1:
        st.markdown(
            '<div class="timeline-card"><h4>1. Compras</h4>'
            "Se registran durante el período de facturación. Cada compra tiene fecha de "
            "autorización y puede generar intereses desde ese momento si no se paga el "
            "balance completo.</div>",
            unsafe_allow_html=True,
        )
    with t2:
        st.markdown(
            '<div class="timeline-card"><h4>2. Fecha de corte</h4>'
            "El banco cierra el período, suma compras, avances, intereses y comisiones, y "
            "genera el estado de cuenta con el balance total y el pago mínimo.</div>",
            unsafe_allow_html=True,
        )
    with t3:
        st.markdown(
            '<div class="timeline-card"><h4>3. Fecha límite de pago</h4>'
            "Es el último día para pagar sin mora. Si pagas el total, normalmente no se "
            "cobran intereses por compras. Si pagas menos, el saldo insoluto genera "
            "intereses.</div>",
            unsafe_allow_html=True,
        )
    with t4:
        st.markdown(
            '<div class="timeline-card"><h4>4. Nuevo período</h4>'
            "Las compras posteriores al corte entran en el siguiente ciclo. El pago mínimo "
            "suele incluir intereses, comisiones y una parte del capital; pagar solo el "
            "mínimo alarga la deuda y encarece el crédito.</div>",
            unsafe_allow_html=True,
        )

    st.subheader("Tasas vigentes por entidad")
    df_tarjetas = pd.DataFrame(TASAS_TARJETAS)
    st.dataframe(
        df_tarjetas,
        hide_index=True,
        width="stretch",
        column_config={
            "Tasa anual financiamiento (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "Comisión avance (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "TAE publicada (%)": st.column_config.NumberColumn(format="%.2f%%"),
        },
    )
    st.caption(
        "La comisión por avance se cobra una sola vez sobre el monto retirado. Además, el "
        "avance genera intereses a la tasa anual de financiamiento de la tarjeta. La TAE "
        "incluye cargos y comisiones y su metodología puede variar entre entidades."
    )

    graf_tarjetas = df_tarjetas.set_index("Entidad")[
        ["Tasa anual financiamiento (%)", "Comisión avance (%)"]
    ]
    st.bar_chart(graf_tarjetas, height=340, color=["#123B6D", "#C9A227"])

    st.subheader("Simulador de un ciclo de facturación")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Interés sobre compras", formato_rd(sim_tarjeta["interes_compra"]), border=True)
    s2.metric("Comisión por avance", formato_rd(sim_tarjeta["comision_avance"]), border=True)
    s3.metric("Costo total del avance", formato_rd(sim_tarjeta["costo_avance"]), border=True)
    s4.metric("Saldo después del pago", formato_rd(sim_tarjeta["saldo_despues_pago"]), border=True)

    desglose = pd.DataFrame(
        {
            "Concepto": [
                "Compra del mes",
                f"Interés mensual sobre compra ({sim_tarjeta['tasa_mensual_pct']:.2f}%)",
                "Pago realizado",
                "Avance de efectivo",
                "Comisión por avance",
                "Interés mensual sobre avance",
                "Saldo estimado después del pago",
            ],
            "Monto (RD$)": [
                compra,
                sim_tarjeta["interes_compra"],
                -pago,
                avance,
                sim_tarjeta["comision_avance"],
                sim_tarjeta["interes_avance"],
                sim_tarjeta["saldo_despues_pago"],
            ],
        }
    )
    st.dataframe(
        desglose,
        hide_index=True,
        width="stretch",
        column_config={"Monto (RD$)": st.column_config.NumberColumn(format="%,.2f")},
    )

    st.warning(
        "Un avance de efectivo es una de las operaciones más caras de la tarjeta: pagas "
        "comisión inmediata y, si no liquidas el balance, intereses desde el primer día. "
        "Úsalo solo para una emergencia real."
    )

# ===========================================================================
# TAB 3 - DEUDA PÚBLICA
# ===========================================================================
with tab_deuda:
    st.subheader("Funciones del Ministerio de Hacienda")
    st.write(
        "El Ministerio de Hacienda y Economía dirige la política fiscal del Gobierno: "
        "ingresos, gastos y financiamiento. Su objetivo es mantener la sostenibilidad fiscal "
        "de corto, mediano y largo plazo."
    )
    funciones = [
        "Formular y dirigir la política fiscal y el presupuesto general del Estado.",
        "Coordinar la ejecución del presupuesto, la tesorería y la contabilidad gubernamental.",
        "Administrar el crédito público y la deuda interna y externa.",
        "Emitir y colocar títulos valores y atender el servicio de la deuda.",
        "Diseñar la política tributaria y supervisar la recaudación de ingresos.",
        "Evaluar la inversión pública y las compras y contrataciones del Estado.",
        "Producir estadísticas fiscales y rendir cuentas con transparencia.",
        "Coordinar con el BCRD, organismos internacionales y otras entidades públicas.",
    ]
    for f in funciones:
        st.markdown(f"- {f}")

    st.subheader("Letras, bonos y obligaciones")
    instrumentos = pd.DataFrame(
        {
            "Instrumento": ["Letras", "Bonos", "Obligaciones"],
            "Plazo": ["Corto plazo (hasta 1 año)", "Mediano y largo plazo (más de 1 año)", "Largo plazo / categoría amplia"],
            "Forma de pago": [
                "Cupón cero: se compran con descuento y se pagan al valor nominal.",
                "Pagan cupones periódicos (normalmente semestrales o anuales) y devuelven el principal al vencimiento.",
                "Pueden pagar cupones y tener garantías o condiciones específicas; es un término amplio dentro del crédito público.",
            ],
            "Uso típico": [
                "Manejo de liquidez y necesidades temporales del Tesoro.",
                "Financiar inversión pública y refinanciar deuda.",
                "Financiamiento de largo plazo y estructuración de pasivos.",
            ],
        }
    )
    st.dataframe(instrumentos, hide_index=True, width="stretch")

    st.subheader("Rendimientos vigentes de referencia")
    df_rend = pd.DataFrame(RENDIMIENTOS)
    st.dataframe(
        df_rend,
        hide_index=True,
        width="stretch",
        column_config={"Rendimiento (%)": st.column_config.NumberColumn(format="%.2f%%")},
    )
    st.caption(
        f"Tasa de política monetaria del BCRD: {TPM_BCRD:.2f}% anual (noviembre 2026). "
        "Los rendimientos corresponden a las fechas indicadas y pueden variar en el mercado secundario."
    )

    graf_rend = df_rend.set_index("Instrumento")["Rendimiento (%)"].sort_values()
    st.bar_chart(graf_rend, height=420, color="#123B6D", horizontal=True)

    st.subheader("Simulador de inversión en un bono")
    i1, i2, i3 = st.columns(3)
    i1.metric("Capital invertido", formato_rd(inv_monto), border=True)
    i2.metric("Valor al vencimiento", formato_rd(vf), border=True)
    i3.metric("Ganancia estimada", formato_rd(ganancia), border=True)
    st.caption(
        "Cálculo con capitalización anual simple del rendimiento. No incluye impuestos, "
        "comisiones de intermediación ni cambios en la tasa de mercado."
    )

    st.info(
        "Los títulos del BCRD son instrumentos de política monetaria; los bonos del "
        "Ministerio de Hacienda financian al Gobierno. Ambos son de renta fija, pero tienen "
        "distinto emisor, plazo, riesgo y tratamiento fiscal."
    )

# ===========================================================================
# TAB 4 - FUENTES
# ===========================================================================
with tab_fuentes:
    st.subheader("Fuentes consultadas")
    st.write(
        "Las tasas y rendimientos cambian con frecuencia. Para tomar una decisión financiera, "
        "verifica siempre la fecha de vigencia y confirma las condiciones con la entidad."
    )
    from finanzas_rd import FUENTES

    df_fuentes = pd.DataFrame(FUENTES)
    st.dataframe(df_fuentes, hide_index=True, width="stretch")

    st.subheader("Cómo ejecutar este dashboard")
    st.code("streamlit run dashboard.py", language="bash")
    st.markdown(
        "Si estás en Windows y el comando no se reconoce, prueba:\n\n"
        "```bash\npython -m streamlit run dashboard.py\n```"
    )

    st.subheader("Nota metodológica")
    st.markdown(
        "- La tabla de amortización usa la fórmula de anualidad vencida: "
        "`R = C × [i(1+i)^n] / [(1+i)^n − 1]`.\n"
        "- La tasa mensual es la tasa anual nominal dividida entre 12.\n"
        "- Las cifras se redondean al centavo; por eso la suma de intereses de la tabla "
        "puede diferir en centavos del total calculado con la cuota exacta.\n"
        "- Los rendimientos de bonos y títulos se presentan como referencia, no como "
        "una oferta de inversión."
    )

st.divider()
st.caption(
    "Dashboard elaborado como apoyo del informe PartMe II · Diciembre 2026 · "
    "República Dominicana"
)
