"""
validador.py
Compara el remitente de cada correo (leído del JSON) con el Excel de clientes.
"""
import json
import re
from pathlib import Path
import pandas as pd

RUTA_EXCEL = Path("datos/clientes.xlsx")  # cambia si el nombre es distinto
CARPETA_CORREOS = Path("datos/correos_crudos")
RUTA_SALIDA = Path("datos/validacion_muestra.csv")
N_PRUEBA = 5


def cargar_clientes(ruta=RUTA_EXCEL):
    df = pd.read_excel(ruta)
    df.columns = [str(c).strip().lower() for c in df.columns]
    col_correo = next(
        (c for c in df.columns if "correo" in c or "email" in c or "mail" in c),
        None,
    )
    if col_correo is None:
        raise ValueError(f"No encontré columna de correo. Columnas: {list(df.columns)}")
    df["correo_norm"] = df[col_correo].astype(str).str.strip().str.lower()
    return df, col_correo


def obtener_remitente(datos_json):
    """Lee la dirección del remitente desde la clave 'from' del JSON."""
    origen = datos_json.get("from", "")
    if isinstance(origen, dict):
        return str(origen.get("address", "")).strip().lower()
    texto = str(origen).lower()
    m = re.search(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", texto)
    return m.group(0) if m else texto.strip()


def validar_remitente(direccion, df_clientes):
    fila = df_clientes[df_clientes["correo_norm"] == direccion]
    if fila.empty:
        return {"valido": False, "motivo": "no está en el Excel de clientes"}
    return {"valido": True, "motivo": "coincide con cliente"}


if __name__ == "__main__":
    df_clientes, col = cargar_clientes()
    print(f"Clientes cargados: {len(df_clientes)} (columna de correo: '{col}')")

    archivos = sorted(CARPETA_CORREOS.glob("correo_*.json"))[:N_PRUEBA]

    filas = []
    for ruta in archivos:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        direccion = obtener_remitente(datos)
        r = validar_remitente(direccion, df_clientes)
        print(f"{ruta.name} | {direccion} -> {'✅' if r['valido'] else '❌'} {r['motivo']}")
        filas.append({
            "archivo": ruta.name,
            "remitente": direccion,
            "valido": r["valido"],
            "motivo": r["motivo"],
        })

    pd.DataFrame(filas).to_csv(RUTA_SALIDA, index=False, encoding="utf-8-sig")
    print(f"\nResultados guardados en {RUTA_SALIDA}")