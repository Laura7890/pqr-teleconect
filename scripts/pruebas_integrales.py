"""
pruebas_integrales.py
Corre el pipeline completo sobre 50 correos reales y guarda los resultados.
"""
import time
from pathlib import Path

import pandas as pd

from main import procesar_correo

CARPETA = Path("datos/correos_crudos")
N = 50
SALIDA = Path("datos/resultados_pruebas.csv")

filas = []
for ruta in sorted(CARPETA.glob("correo_*.json"))[:N]:
    inicio = time.time()
    try:
        r = procesar_correo(ruta)
        ok, error = True, ""
    except Exception as e:
        r, ok, error = {}, False, f"{type(e).__name__}: {e}"

    filas.append({
        "archivo": ruta.name,
        "ok": ok,
        "error": error,
        "tipo": r.get("tipo", ""),
        "categoria": r.get("categoria", ""),
        "validado": r.get("notas", "") == "validado",
        "tiene_nombre": bool(r.get("nombre")),
        "tiene_cedula": bool(r.get("cedula")),
        "tiene_telefono": bool(r.get("telefono")),
        "tiene_borrador": bool(r.get("borrador")),
        "segundos": round(time.time() - inicio, 3),
    })

df = pd.DataFrame(filas)
df.to_csv(SALIDA, index=False, encoding="utf-8-sig")

print(f"Correos probados: {len(df)}")
print(f"Ejecutados sin error: {df['ok'].sum()} ({df['ok'].mean():.0%})")
print(f"Validados contra el Excel: {df['validado'].sum()}")
print(f"Con nombre: {df['tiene_nombre'].sum()} | cédula: {df['tiene_cedula'].sum()} | teléfono: {df['tiene_telefono'].sum()}")
print(f"Con borrador: {df['tiene_borrador'].sum()}")
print(f"Tiempo promedio por correo: {df['segundos'].mean():.3f} s")
print(f"Resultados guardados en {SALIDA}")