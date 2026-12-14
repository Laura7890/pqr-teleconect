"""
etiquetar_con_claude.py
Etiqueta automaticamente los 500 correos usando Claude Haiku via API.
Guarda las etiquetas en datos/etiquetas.csv de forma incremental.

Autor: Laura Vanegas - Proyecto PQR Teleconnect
"""

import os
import json
import csv
import time
import re
from pathlib import Path
from html import unescape
from dotenv import load_dotenv
from anthropic import Anthropic

# ==================== CONFIGURACION ====================

load_dotenv()

CARPETA_CORREOS = Path(__file__).parent.parent / "datos" / "correos_crudos"
ARCHIVO_SALIDA = Path(__file__).parent.parent / "datos" / "etiquetas.csv"

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

MODELO = "claude-haiku-4-5-20251001"

# ==================== PROMPT ====================

SYSTEM_PROMPT = """Eres un experto en clasificacion de correos de PQR (Peticiones, Quejas y Reclamos) 
para una empresa colombiana de telecomunicaciones (Teleconnect Soacha).

Clasifica cada correo segun 3 dimensiones:

TIPO (elige UNA):
- peticion: el cliente pide algo (retiro, cambio, informacion, actualizacion)
- queja: el cliente se queja de algo (mal servicio, demora, inconformidad)
- otro: no es PQR (publicidad, spam, correos internos)

CATEGORIA (elige UNA):
- sin_info: faltan datos esenciales del titular
- retiro: cancelacion del servicio
- cambio_titular: cambio del titular del contrato
- actualizacion_datos: actualizar telefono, correo, direccion
- facturacion: pagos, facturas, cobros
- soporte_tecnico: fallas de internet, TV, señal
- informativo: solo informa, no requiere accion
- spam_publicidad: promociones no relacionadas
- otro: no encaja en ninguna categoria

PRIORIDAD (elige UNA):
- alta: urgente, menciona SIC, tono muy molesto, lleva muchos dias
- media: gestion estandar (DEFAULT)
- baja: consulta simple, no urgente

Responde SIEMPRE y UNICAMENTE con un JSON valido en este formato exacto:
{"tipo": "peticion", "categoria": "retiro", "prioridad": "media"}

No agregues explicaciones. Solo el JSON."""

# ==================== FUNCIONES ====================

def extraer_asunto(correo):
    return correo.get("subject") or "(sin asunto)"

def extraer_remitente(correo):
    f = correo.get("from")
    if isinstance(f, dict):
        return f.get("email", "desconocido")
    if isinstance(f, list) and f:
        return f[0].get("email", "desconocido") if isinstance(f[0], dict) else "desconocido"
    return "desconocido"

def extraer_cuerpo(correo):
    body = correo.get("body")
    if isinstance(body, dict):
        texto = body.get("text") or body.get("html") or ""
    else:
        texto = str(body) if body else ""
    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = unescape(texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto[:2000]

def clasificar_correo(correo_dict):
    asunto = extraer_asunto(correo_dict)
    cuerpo = extraer_cuerpo(correo_dict)
    mensaje_usuario = f"ASUNTO: {asunto}\n\nCUERPO:\n{cuerpo}"
    try:
        respuesta = client.messages.create(
            model=MODELO,
            max_tokens=100,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": mensaje_usuario}]
        )
        texto_respuesta = respuesta.content[0].text.strip()
        # Limpiar posibles bloques de markdown
        if texto_respuesta.startswith("```"):
            texto_respuesta = re.sub(r"^```(?:json)?\s*", "", texto_respuesta)
            texto_respuesta = re.sub(r"\s*```$", "", texto_respuesta)
        etiquetas = json.loads(texto_respuesta)
        return etiquetas
    except json.JSONDecodeError:
        print(f"  Error parseando JSON. Respuesta: {texto_respuesta[:100]}")
        return {"tipo": "otro", "categoria": "otro", "prioridad": "media"}
    except Exception as e:
        print(f"  Error de API: {e}")
        return None

# ==================== PROCESAR ====================

print("=" * 60)
print("ETIQUETADO AUTOMATICO CON CLAUDE HAIKU")
print("=" * 60)

archivos = sorted(CARPETA_CORREOS.glob("*.json"))
print(f"Correos encontrados: {len(archivos)}")
print(f"Modelo: {MODELO}")
print()

if not archivos:
    print("ERROR: no se encontraron correos en datos/correos_crudos/")
    exit(1)

etiquetas_existentes = set()
if ARCHIVO_SALIDA.exists():
    with open(ARCHIVO_SALIDA, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        etiquetas_existentes = {row["archivo"] for row in reader}
    print(f"Ya existen {len(etiquetas_existentes)} etiquetas previas. Se omiten.")
    print()

modo = "a" if ARCHIVO_SALIDA.exists() else "w"
with open(ARCHIVO_SALIDA, modo, encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["archivo", "asunto", "remitente", "fecha",
                                             "tipo", "categoria", "prioridad", "notas"])
    if modo == "w":
        writer.writeheader()
    
    procesados = 0
    omitidos = 0
    errores = 0
    inicio = time.time()
    
    for i, archivo in enumerate(archivos, 1):
        if archivo.name in etiquetas_existentes:
            omitidos += 1
            continue
        try:
            with open(archivo, "r", encoding="utf-8") as fc:
                correo = json.load(fc)
            asunto = extraer_asunto(correo)
            remitente = extraer_remitente(correo)
            fecha = correo.get("date", "")
            etiquetas = clasificar_correo(correo)
            if etiquetas is None:
                errores += 1
                print(f"  [{i:03d}/{len(archivos)}] ERROR saltado: {archivo.name}")
                continue
            writer.writerow({
                "archivo": archivo.name,
                "asunto": asunto,
                "remitente": remitente,
                "fecha": str(fecha),
                "tipo": etiquetas.get("tipo", "otro"),
                "categoria": etiquetas.get("categoria", "otro"),
                "prioridad": etiquetas.get("prioridad", "media"),
                "notas": "AUTO: etiquetado por Claude Haiku"
            })
            f.flush()
            procesados += 1
            if i % 10 == 0:
                print(f"  [{i:03d}/{len(archivos)}] {etiquetas.get('tipo'):10s} | {etiquetas.get('categoria'):20s} | {etiquetas.get('prioridad'):6s} | {asunto[:35]}")
            time.sleep(0.3)
        except Exception as e:
            errores += 1
            print(f"  [{i:03d}/{len(archivos)}] Error general: {e}")

tiempo_total = time.time() - inicio

print()
print("=" * 60)
print("RESUMEN FINAL")
print("=" * 60)
print(f"Correos procesados nuevos: {procesados}")
print(f"Correos omitidos (ya existian): {omitidos}")
print(f"Errores: {errores}")
print(f"Tiempo total: {tiempo_total/60:.1f} minutos")
print(f"Archivo generado: {ARCHIVO_SALIDA}")
print()
print("SIGUIENTE PASO: abrir el etiquetador visual para validar 30-50 muestras:")
print("  C:\\Anaconda\\python.exe -m streamlit run scripts/etiquetador.py")