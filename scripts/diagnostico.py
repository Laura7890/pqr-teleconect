import json
from pathlib import Path
import joblib
from limpieza import limpiar_texto_v2

m_tipo = joblib.load("modelos/modelo_tipo.pkl")
print("Tipo de objeto:", type(m_tipo))
if hasattr(m_tipo, "steps"):
    print("Pasos del pipeline:", [nombre for nombre, _ in m_tipo.steps])

ruta = sorted(Path("datos/correos_crudos").glob("correo_*.json"))[0]
body = json.loads(ruta.read_text(encoding="utf-8")).get("body", "")
print("\nLargo del body original:", len(body))
print("Inicio del body:", body[:200])

texto = limpiar_texto_v2(body)
print("\nLargo del texto limpio:", len(texto))
print("Texto limpio:", texto[:200])

ejemplos = [
    "no me funciona el servicio de internet y quiero una queja formal",
    "solicito el cambio de titular de la línea a mi nombre",
]
for e in ejemplos:
    print("\nPrueba:", e)
    print("Predicción:", m_tipo.predict([limpiar_texto_v2(e)])[0])