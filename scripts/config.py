"""
config.py
Un solo lugar para decidir qué fecha se usa como "hoy".
"""
from datetime import datetime

import pandas as pd

# "ultimo_correo": usa el correo más reciente de la base (proyecto con datos históricos)
# "real": usa la fecha de hoy (cuando el sistema reciba correos actuales por API)
# "fija": usa FECHA_FIJA (para pruebas con una fecha específica)
MODO_FECHA = "ultimo_correo"
FECHA_FIJA = "2026-10-13"
ZONA = "America/Bogota"


def fecha_referencia(base=None):
    if MODO_FECHA == "real":
        return pd.Timestamp(datetime.now()).normalize()
    if MODO_FECHA == "fija":
        return pd.Timestamp(FECHA_FIJA)
    if base is None or base["fecha_dt"].dropna().empty:
        raise ValueError("Hace falta la base para calcular el último correo")
    return base["fecha_dt"].max()