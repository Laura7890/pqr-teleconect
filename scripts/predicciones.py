"""
predicciones.py
KPI 17: pronóstico de volumen de correos con regresión lineal.
KPI 16: riesgo de vencimiento SIC (15 días hábiles).
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from pathlib import Path

from config import ZONA, fecha_referencia

PLAZO_SIC = 15



def cargar_base():
    """Une los correos etiquetados y los procesados, y agrega la fecha leída."""
    base = pd.read_csv("datos/etiquetas_v2.csv")
    ruta_nuevos = Path("datos/procesados.csv")
    if ruta_nuevos.exists():
        nuevos = pd.read_csv(ruta_nuevos)
        base = pd.concat([base, nuevos]).drop_duplicates("archivo", keep="last")

    fechas = pd.to_datetime(base["fecha"], errors="coerce", utc=True)
    base["fecha_dt"] = fechas.dt.tz_convert(ZONA).dt.tz_localize(None).dt.normalize()
    return base


def pronostico_volumen(base, dias_adelante=7):
    """KPI 17: ajusta una línea a los correos por día y la extiende."""
    serie = base.dropna(subset=["fecha_dt"]).groupby("fecha_dt").size()
    serie = serie.asfreq("D", fill_value=0)

    x = np.arange(len(serie)).reshape(-1, 1)
    y = serie.values

    modelo = LinearRegression().fit(x, y)
    r2 = r2_score(y, modelo.predict(x))

    x_futuro = np.arange(len(serie), len(serie) + dias_adelante).reshape(-1, 1)
    y_futuro = np.maximum(modelo.predict(x_futuro), 0).round(1)
    fechas_futuras = pd.date_range(
        serie.index[-1] + pd.Timedelta(days=1), periods=dias_adelante, freq="D"
    )
    pronostico = pd.Series(y_futuro, index=fechas_futuras)

    return serie, pronostico, r2, modelo.coef_[0]


def riesgo_sic(base, hoy=None):
    """KPI 16: cuántos días hábiles le quedan a cada PQR para vencer."""
    if hoy is None:
        hoy = pd.Timestamp.now(tz=ZONA).tz_localize(None).normalize()

    f = base.dropna(subset=["fecha_dt"]).copy()
    f["dias_habiles"] = np.busday_count(
        f["fecha_dt"].values.astype("datetime64[D]"),
        np.datetime64(hoy.date()),
    )
    f["dias_restantes"] = PLAZO_SIC - f["dias_habiles"]

    def semaforo(d):
        if d < 0:
            return "Vencido"
        if d <= 2:
            return "Rojo"
        if d <= 5:
            return "Amarillo"
        return "Verde"

    f["riesgo"] = f["dias_restantes"].apply(semaforo)
    return f[["archivo", "asunto", "fecha_dt", "dias_habiles", "dias_restantes", "riesgo"]]

def riesgo_activo(base):
    """Separa las PQRs activas (dentro de 15 días hábiles) de las históricas."""
    riesgo = riesgo_sic(base)
    activos = riesgo[riesgo["dias_habiles"] <= PLAZO_SIC].copy()
    historicos = riesgo[riesgo["dias_habiles"] > PLAZO_SIC]
    return activos, len(historicos)


if __name__ == "__main__":
    base = cargar_base()

    serie, pron, r2, pendiente = pronostico_volumen(base)
    print(f"Pendiente de la tendencia: {pendiente:+.2f} correos por día")
    print(f"R² del ajuste: {r2:.3f}")
    print("Pronóstico próximos 7 días:")
    print(pron.to_string())

    riesgo = riesgo_sic(base)
    print("\nRiesgo SIC:")
    print(riesgo["riesgo"].value_counts().to_string())