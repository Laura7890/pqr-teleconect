import json
from pathlib import Path
import pandas as pd
from extractor_ner import extraer_datos

CARPETA = Path("datos/correos_crudos")
SALIDA = Path("datos/ner_muestra.csv")

filas = []
for ruta in sorted(CARPETA.glob("correo_*.json"))[:5]:
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    resultado = extraer_datos(datos.get("body", ""))
    print(ruta.name, resultado)
    filas.append({"archivo": ruta.name, **resultado})

pd.DataFrame(filas).to_csv(SALIDA, index=False, encoding="utf-8-sig")
print(f"\nGuardado en {SALIDA}")