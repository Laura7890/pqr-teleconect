"""
main.py
Pipeline completo: clasifica, extrae, valida y genera borrador
para los correos que aún no están procesados.
Uso: C:\\Anaconda\\python.exe scripts\\main.py
"""
import json
from pathlib import Path

import joblib
import pandas as pd

from limpieza import limpiar_texto_v2
from extractor_ner import extraer_datos
from validador import cargar_clientes, obtener_remitente, validar_remitente
from generador_borrador import generar_borrador
from cuerpo import obtener_cuerpo

CARPETA = Path("datos/correos_crudos")
SALIDA = Path("datos/procesados.csv")

_modelos = {}
_clientes = None


def _cargar_modelos():
    if not _modelos:
        _modelos["tipo"] = joblib.load("modelos/modelo_tipo.pkl")
        _modelos["categoria"] = joblib.load("modelos/modelo_categoria.pkl")
    return _modelos


def _cargar_clientes():
    global _clientes
    if _clientes is None:
        _clientes, _ = cargar_clientes()
    return _clientes


def prioridad_de(tipo):
    # Regla simple: las quejas son prioridad alta. Se puede ajustar.
    return {"queja": "alta", "peticion": "media"}.get(tipo, "baja")


def procesar_correo(ruta):
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    body = obtener_cuerpo(datos)
    modelos = _cargar_modelos()
    texto = limpiar_texto_v2(body)

    tipo = modelos["tipo"].predict([texto])[0]
    categoria = modelos["categoria"].predict([texto])[0]

    ner = extraer_datos(body)
    direccion = obtener_remitente(datos)
    val = validar_remitente(direccion, _cargar_clientes())

    datos_cliente = {k: v for k, v in {
        "nombre": ner["nombre"],
        "telefono": ner["telefono"],
    }.items() if v}
    try:
        borrador = generar_borrador(categoria, datos_cliente=datos_cliente)["texto"]
    except Exception:
        borrador = ""

    return {
        "archivo": ruta.name,
        "asunto": datos.get("subject", ""),
        "remitente": direccion,
        "fecha": datos.get("date", ""),
        "tipo": tipo,
        "categoria": categoria,
        "prioridad": prioridad_de(tipo),
        "notas": "validado" if val["valido"] else "remitente no encontrado",
        "nombre": ner["nombre"],
        "cedula": ner["cedula"],
        "telefono": ner["telefono"],
        "borrador": borrador,
    }


def procesar_nuevos():
    ya = set(pd.read_csv(SALIDA)["archivo"]) if SALIDA.exists() else set()
    nuevos = [r for r in sorted(CARPETA.glob("correo_*.json")) if r.name not in ya]
    filas = [procesar_correo(r) for r in nuevos]
    if filas:
        pd.DataFrame(filas).to_csv(
            SALIDA,
            mode="a" if SALIDA.exists() else "w",
            header=not SALIDA.exists(),
            index=False,
            encoding="utf-8-sig",
        )
    return len(filas)


if __name__ == "__main__":
    n = procesar_nuevos()
    print(f"Correos procesados: {n}")