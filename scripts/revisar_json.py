import json
from pathlib import Path

ruta = Path("datos/correos_crudos/correo_0001.json")
datos = json.loads(ruta.read_text(encoding="utf-8"))

print("Claves del JSON:", list(datos.keys()))
for k, v in datos.items():
    if "from" in k.lower() or "remit" in k.lower() or "sender" in k.lower():
        print(f"{k} = {v}")