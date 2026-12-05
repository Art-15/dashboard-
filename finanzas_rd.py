# -*- coding: utf-8 -*-
"""
Datos y cálculos compartidos para el informe y el dashboard financiero.
República Dominicana - diciembre 2026.
"""

from __future__ import annotations

import math
from typing import Any

import pandas as pd

# ---------------------------------------------------------------------------
# Parámetros base del préstamo hipotecario (tomados de PartMe.docx)
# ---------------------------------------------------------------------------
MONTO_HIPOTECARIO = 4_000_000.0
TASA_HIPOTECARIA_ANUAL = 12.15  # % anual, Scotiabank (PartMe)
PLAZO_HIPOTECARIO_ANIOS = 20

TASAS_HIPOTECARIAS: list[dict[str, Any]] = [
    {"Entidad": "Scotiabank", "Tasa anual (%)": 12.15, "Fuente": "PartMe / tarifario Scotiabank"},
    {"Entidad": "Banco Popular", "Tasa anual (%)": 12.50, "Fuente": "PartMe / tarifario Banco Popular"},
    {"Entidad": "Banco Caribe", "Tasa anual (%)": 12.50, "Fuente": "PartMe / tarifario Banco Caribe"},
    {"Entidad": "Banreservas", "Tasa anual (%)": 13.14, "Fuente": "PartMe / tarifario Banreservas"},
    {"Entidad": "Banco López de Haro", "Tasa anual (%)": 14.95, "Fuente": "PartMe / tarifario López de Haro"},
]

# ---------------------------------------------------------------------------
# Tarjetas de crédito: tasas y comisiones vigentes consultadas (2026)
# La comisión por avance se cobra una vez; además, el monto avanza y genera
# intereses a la tasa anual de financiamiento de la tarjeta.
# ---------------------------------------------------------------------------
TASAS_TARJETAS: list[dict[str, Any]] = [
    {
        "Entidad": "Banco Popular",
        "Tasa anual financiamiento (%)": 60.00,
        "Comisión avance (%)": 6.25,
        "TAE publicada (%)": None,
        "Vigencia / fuente": "Tarifario jun-2026; ficha de producto JetBlue",
    },
    {
        "Entidad": "Banreservas",
        "Tasa anual financiamiento (%)": 60.00,
        "Comisión avance (%)": 6.25,
        "TAE publicada (%)": 60.63,
        "Vigencia / fuente": "Tarifario abr-2026; Visa SER 35%-45%",
    },
    {
        "Entidad": "Banco BHD",
        "Tasa anual financiamiento (%)": 60.00,
        "Comisión avance (%)": 6.25,
        "TAE publicada (%)": 79.59,
        "Vigencia / fuente": "Tarifario nov-2026",
    },
    {
        "Entidad": "Scotiabank",
        "Tasa anual financiamiento (%)": 60.00,
        "Comisión avance (%)": 6.25,
        "TAE publicada (%)": 60.28,
        "Vigencia / fuente": "Tarifario may-2026; Visa Infinite 54% / 5.63%",
    },
    {
        "Entidad": "APAP",
        "Tasa anual financiamiento (%)": 60.00,
        "Comisión avance (%)": 6.25,
        "TAE publicada (%)": 79.59,
        "Vigencia / fuente": "Tarifario sep-2026",
    },
]

# ---------------------------------------------------------------------------
# Rendimientos de referencia de títulos públicos (fechas indicadas)
# ---------------------------------------------------------------------------
RENDIMIENTOS: list[dict[str, Any]] = [
    {"Instrumento": "Letras del BCRD - 203 días", "Fecha": "16/09/2026", "Rendimiento (%)": 8.09, "Tipo": "BCRD"},
    {"Instrumento": "Letras del BCRD - 350 días", "Fecha": "16/09/2026", "Rendimiento (%)": 8.41, "Tipo": "BCRD"},
    {"Instrumento": "Notas del BCRD - venc. 2028", "Fecha": "18/11/2026", "Rendimiento (%)": 9.99, "Tipo": "BCRD"},
    {"Instrumento": "Notas del BCRD - venc. 2030", "Fecha": "18/11/2026", "Rendimiento (%)": 10.25, "Tipo": "BCRD"},
    {"Instrumento": "Notas del BCRD - venc. 2031", "Fecha": "18/11/2026", "Rendimiento (%)": 11.00, "Tipo": "BCRD"},
    {"Instrumento": "Bono soberano USD - 2036", "Fecha": "13/11/2026", "Rendimiento (%)": 6.94, "Tipo": "Soberano USD"},
    {"Instrumento": "Bono soberano USD - 10 años", "Fecha": "08/10/2026", "Rendimiento (%)": 7.07, "Tipo": "Soberano USD"},
    {"Instrumento": "Bono doméstico MH1-2032", "Fecha": "31/03/2026", "Rendimiento (%)": 10.04, "Tipo": "Hacienda DOP"},
    {"Instrumento": "Bono doméstico MH1-2034", "Fecha": "31/03/2026", "Rendimiento (%)": 10.25, "Tipo": "Hacienda DOP"},
    {"Instrumento": "Bono doméstico MH1-2041", "Fecha": "31/03/2026", "Rendimiento (%)": 10.82, "Tipo": "Hacienda DOP"},
]

TPM_BCRD = 5.50  # % anual, noviembre 2026

FUENTES: list[dict[str, str]] = [
    {
        "Tema": "Préstamo hipotecario y tabla de amortización",
        "Fuente": "PartMe.docx (documento base) y tarifarios de Scotiabank, Banco Popular, Banco Caribe, Banreservas y Banco López de Haro.",
        "URL": "Documento local PartMe.docx",
    },
    {
        "Tema": "Tarjetas de crédito - Scotiabank",
        "Fuente": "Scotiabank República Dominicana. Tarifas de Tarjetas de Crédito Personales, vigentes desde el 01/05/2026.",
        "URL": "https://do.scotiabank.com/banca-personal/tarifas/tarifas-tarjetas-credito.html",
    },
    {
        "Tema": "Tarjetas de crédito - Banreservas",
        "Fuente": "Banreservas. Tarifario de productos y servicios / Credimás, revisión 2026.",
        "URL": "https://www.banreservas.com/personal/tarjetas/visa-clasica-y-mastercard-standard/",
    },
    {
        "Tema": "Tarjetas de crédito - BHD",
        "Fuente": "Banco BHD. Tarifario de Productos y Servicios, noviembre 2026.",
        "URL": "https://bhd.com.do/homepage-personal/otros-servicios/services-and-accounts/68",
    },
    {
        "Tema": "Tarjetas de crédito - APAP",
        "Fuente": "APAP. Tarifario de Productos y Servicios y Escala de Tasas, septiembre 2026.",
        "URL": "https://apap.com.do/wp-content/uploads/2021/09/Tarifario-Escala-de-Tasas-Activas-y-Pasivas-vigente-01-de-Septiembre-2026.pdf",
    },
    {
        "Tema": "Tarjetas de crédito - Banco Popular",
        "Fuente": "Banco Popular Dominicano. Tarifario de servicios, junio 2026; fichas de productos.",
        "URL": "https://www.popular.com.do/",
    },
    {
        "Tema": "Comparativo de tarjetas",
        "Fuente": "Diario Financiero. Tarjetas de crédito en RD 2026: costos, tipos y cuál elegir (datos SB a octubre 2026).",
        "URL": "https://diariofinanciero.do/tarjetas-de-credito",
    },
    {
        "Tema": "Funciones del Ministerio de Hacienda",
        "Fuente": "Ministerio de Hacienda y Economía. Quiénes somos y Manual de Organización y Funciones 2023.",
        "URL": "https://www.hacienda.gob.do/sobre-nosotros/quienes-somos/",
    },
    {
        "Tema": "Marco legal de la deuda pública",
        "Fuente": "Ley No. 6-06 de Crédito Público y Dirección General de Crédito Público.",
        "URL": "https://www.creditopublico.gob.do/inicio/aprendizaje",
    },
    {
        "Tema": "Letras, bonos y obligaciones",
        "Fuente": "Ley que autoriza al Ministerio de Hacienda a la emisión de títulos valores internos de deuda pública (definiciones de letras y títulos valores).",
        "URL": "https://www.creditopublico.gob.do/",
    },
    {
        "Tema": "Rendimientos BCRD",
        "Fuente": "Banco Central de la República Dominicana. Resultados de subastas de Letras y Notas, 2026.",
        "URL": "https://www.bancentral.gov.do/",
    },
    {
        "Tema": "Rendimientos de bonos soberanos",
        "Fuente": "Ministerio de Hacienda y Economía. Informe Trimestral de Deuda Pública, enero-marzo 2026; prensa económica noviembre 2026.",
        "URL": "https://www.creditopublico.gob.do/inicio/mercado_de_capitales",
    },
]


def calcular_amortizacion(
    monto: float = MONTO_HIPOTECARIO,
    tasa_anual_pct: float = TASA_HIPOTECARIA_ANUAL,
    plazo_anios: int = PLAZO_HIPOTECARIO_ANIOS,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Devuelve la tabla de amortización y un resumen del préstamo.

    Se calcula con la fórmula de anualidad vencida. Los valores internos se
    mantienen sin redondear y solo se redondean al presentarlos, de modo que
    la última fila cierre exactamente en cero.
    """
    if monto <= 0:
        raise ValueError("El monto debe ser mayor que cero.")
    if tasa_anual_pct < 0:
        raise ValueError("La tasa no puede ser negativa.")
    if plazo_anios <= 0:
        raise ValueError("El plazo debe ser mayor que cero.")

    n_meses = int(plazo_anios * 12)
    tasa_mensual = tasa_anual_pct / 100 / 12

    if tasa_mensual == 0:
        cuota = monto / n_meses
    else:
        cuota = monto * (tasa_mensual * (1 + tasa_mensual) ** n_meses) / (
            (1 + tasa_mensual) ** n_meses - 1
        )

    saldo = float(monto)
    filas: list[dict[str, float | int]] = []

    for mes in range(1, n_meses + 1):
        interes = saldo * tasa_mensual
        if mes == n_meses:
            capital = saldo
            cuota_mes = interes + capital
        else:
            capital = cuota - interes
            cuota_mes = cuota

        saldo_final = saldo - capital
        filas.append(
            {
                "Mes": mes,
                "Saldo inicial": round(saldo, 2),
                "Cuota": round(cuota_mes, 2),
                "Intereses": round(interes, 2),
                "Capital amortizado": round(capital, 2),
                "Saldo final": round(saldo_final, 2),
            }
        )
        saldo = saldo_final

    df = pd.DataFrame(filas)
    cuota_redondeada = round(cuota, 2)
    total_pagado = round(cuota_redondeada * n_meses, 2)
    resumen = {
        "monto": round(float(monto), 2),
        "tasa_anual_pct": round(float(tasa_anual_pct), 4),
        "tasa_mensual_pct": round(tasa_mensual * 100, 6),
        "plazo_anios": int(plazo_anios),
        "n_meses": n_meses,
        "cuota": cuota_redondeada,
        "cuota_exacta": cuota,
        "total_pagado": total_pagado,
        "total_intereses": round(total_pagado - monto, 2),
        "saldo_final": round(float(df["Saldo final"].iloc[-1]), 2),
    }
    return df, resumen


def resumen_tarjeta(
    compra: float,
    tasa_anual_pct: float,
    pago: float,
    avance: float,
    comision_avance_pct: float = 6.25,
) -> dict[str, float]:
    """Cálculo educativo de un ciclo de tarjeta de crédito.

    - Interés del primer mes sobre la compra: compra * tasa mensual.
    - Interés del primer mes sobre el avance: avance * tasa mensual.
    - Comisión del avance: avance * comisión.
    - Saldo después del pago: compra - pago + intereses + avance + comisión.
    """
    tasa_mensual = tasa_anual_pct / 100 / 12
    interes_compra = compra * tasa_mensual
    comision = avance * comision_avance_pct / 100
    interes_avance = avance * tasa_mensual
    saldo = compra + interes_compra - pago + avance + comision + interes_avance
    return {
        "tasa_mensual_pct": tasa_mensual * 100,
        "interes_compra": round(interes_compra, 2),
        "comision_avance": round(comision, 2),
        "interes_avance": round(interes_avance, 2),
        "costo_avance": round(comision + interes_avance, 2),
        "saldo_despues_pago": round(saldo, 2),
    }


def formato_rd(valor: float) -> str:
    """Formato de moneda dominicana para textos."""
    return f"RD${valor:,.2f}"


def tasa_mensual(tasa_anual_pct: float) -> float:
    return tasa_anual_pct / 12


def valor_futuro(monto: float, tasa_anual_pct: float, anios: float) -> float:
    """Capitalización anual, útil para el simulador de bonos."""
    return monto * (1 + tasa_anual_pct / 100) ** anios


def cuota_hipotecaria(monto: float, tasa_anual_pct: float, anios: int) -> float:
    """Cuota de una anualidad vencida, sin generar toda la tabla."""
    n = anios * 12
    i = tasa_anual_pct / 100 / 12
    if i == 0:
        return monto / n
    return monto * (i * (1 + i) ** n) / ((1 + i) ** n - 1)


# Constantes de formato usadas por el dashboard y el generador del informe
COLOR_AZUL = "#123B6D"
COLOR_AZUL_CLARO = "#2E6DA4"
COLOR_DORADO = "#C9A227"
COLOR_VERDE = "#1F7A5C"
COLOR_ROJO = "#B03A2E"
COLOR_GRIS = "#5D6D7E"


if __name__ == "__main__":
    df, res = calcular_amortizacion()
    print(res)
    print(df.head(6).to_string(index=False))
    print(df.tail(6).to_string(index=False))
