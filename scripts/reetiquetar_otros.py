"""
reetiquetar_otros.py
Toma los correos marcados como 'otro' y los reclasifica con un prompt mejorado
que fuerza a Claude a elegir entre peticion y queja cuando sea posible.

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
ARCHIVO_ETIQUETAS = Path(__file__).parent.parent / "datos" / "etiquetas.csv"
ARCHIVO_SALIDA = Path(__file__).parent.parent / "datos" / "etiquetas_v2.csv"

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODELO = "claude-haiku-4-5-20251001"

# ==================== PROMPT MEJORADO ====================

SYSTEM_PROMPT_MEJORADO = """Eres un experto en clasificacion de correos de servicio al cliente 
para Teleconnect, una empresa colombiana de telecomunicaciones.

IMPORTANTE: La mayoria de correos que recibe esta empresa SON PQR (Peticiones, Quejas o Reclamos), 
aunque muchos clientes los escriben de forma desordenada, sin asunto claro, o muy cortos.

Tu tarea es analizar el CONTENIDO del correo (no solo el asunto) y determinar lo siguiente:

TIPO (elige UNA):
- peticion: el cliente pide, solicita, necesita o quiere algo. Senales clave:
  * Verbos de solicitud: "necesito", "quiero", "solicito", "me gustaria", "por favor"
  * Pide informacion, tramites, cambios, retiros, actualizaciones
  * Pregunta sobre su servicio, factura, instalacion
  * Incluso si no usa estas palabras exactas, si el cliente busca una accion de la empresa, es peticion
  
- queja: el cliente esta inconforme, molesto o reclamando. Senales clave:
  * Expresiones negativas: "no funciona", "no sirve", "pesimo", "mal servicio"
  * Frustracion por demoras, errores, cobros incorrectos
  * Tono de reclamo sobre algo que ya paso
  
- otro: SOLO si el correo NO es una PQR real. Ejemplos:
  * Publicidad de otras empresas (newsletters, cotizaciones no solicitadas)
  * Spam evidente
  * Correos internos del callcenter sin informacion del cliente
  * Confirmaciones automaticas de otros sistemas

REGLA CRITICA: Si el correo viene de un cliente (incluso corto, confuso o sin asunto), 
y expresa algo relacionado con el servicio de la empresa, DEBE ser peticion o queja. 
No uses "otro" por comodidad.

CATEGORIA (elige UNA):
- sin_info: el correo claramente es una PQR pero faltan datos del titular para procesarla
- retiro: cancelacion del servicio
- cambio_titular: cambio del titular del contrato
- actualizacion_datos: actualizar telefono, correo, direccion, clave
- facturacion: pagos, facturas, cobros, deudas
- soporte_tecnico: fallas de internet, TV, señal, equipos
- informativo: el cliente solo informa algo, no requiere accion
- spam_publicidad: promociones no relacionadas con el servicio
- otro: solo si no encaja en ninguna anterior

PRIORIDAD (elige UNA):
- alta: urgente, menciona SIC, tono muy molesto, amenaza con denuncia, lleva dias sin respuesta
- media: gestion estandar (DEFAULT)
- baja: consulta simple, informativa, no urgente

Responde SIEMPRE y UNICAMENTE con un JSON valido:
{"tipo": "peticion", "categoria": "retiro", "prioridad": "media"}

Sin explicaciones. Solo el JSON."""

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
    return texto[:2500]

def clasificar_correo(correo_dict):
    asunto = extraer_asunto(correo_dict)
    cuerpo = extraer_cuerpo(correo_dict)
    mensaje = f"ASUNTO: {asunto}\n\nCUERPO:\n{cuerpo}"
    try:
        respuesta = client.messages.create(
            model=MODELO,
            max_tokens=100,
            system=SYSTEM_PROMPT_MEJORADO,
            messages=[{"role": "user", "content": mensaje}]
        )
        texto_resp = respuesta.content[0].text.strip()
        if texto_resp.startswith("```"):
            texto_resp = re.sub(r"^```(?:json)?\s*", "", texto_resp)
            texto_resp = re.sub(r"\s*```$", "", texto_resp)
        return json.loads(texto_resp)
    except Exception as e:
        print(f"  Error: {e}")
        return None

# ==================== PROCESAR ====================

print("=" * 60)
print("REETIQUETADO DE CORREOS 'OTRO' CON PROMPT MEJORADO")
print("=" * 60)

# Cargar etiquetas existentes
with open(ARCHIVO_ETIQUETAS, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    filas = list(reader)

# Identificar los correos marcados como 'otro' en TIPO
correos_otros = [fila for fila in filas if fila["tipo"] == "otro"]
print(f"Total de correos: {len(filas)}")
print(f"Correos marcados como 'otro': {len(correos_otros)}")
print(f"Se van a reclasificar estos {len(correos_otros)} correos.")
print()

# Recorrer y reclasificar solo los 'otros'
cambios_tipo = {"peticion": 0, "queja": 0, "otro": 0}
procesados = 0
inicio = time.time()

for i, fila in enumerate(correos_otros, 1):
    nombre_archivo = fila["archivo"]
    ruta = CARPETA_CORREOS / nombre_archivo
    
    if not ruta.exists():
        print(f"  [{i:03d}/{len(correos_otros)}] Archivo no encontrado: {nombre_archivo}")
        continue
    
    try:
        with open(ruta, "r", encoding="utf-8") as fc:
            correo = json.load(fc)
        
        nuevas_etiquetas = clasificar_correo(correo)
        if nuevas_etiquetas is None:
            continue
        
        tipo_anterior = fila["tipo"]
        tipo_nuevo = nuevas_etiquetas.get("tipo", "otro")
        
        # Actualizar la fila con las nuevas etiquetas
        fila["tipo"] = tipo_nuevo
        fila["categoria"] = nuevas_etiquetas.get("categoria", fila["categoria"])
        fila["prioridad"] = nuevas_etiquetas.get("prioridad", fila["prioridad"])
        fila["notas"] = "AUTO: reetiquetado con prompt mejorado"
        
        cambios_tipo[tipo_nuevo] = cambios_tipo.get(tipo_nuevo, 0) + 1
        procesados += 1
        
        if i % 10 == 0:
            print(f"  [{i:03d}/{len(correos_otros)}] {tipo_anterior} -> {tipo_nuevo} | {fila['asunto'][:40]}")
        
        time.sleep(0.3)
    except Exception as e:
        print(f"  [{i:03d}/{len(correos_otros)}] Error: {e}")

# Guardar el nuevo CSV
with open(ARCHIVO_SALIDA, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["archivo", "asunto", "remitente", "fecha",
                                             "tipo", "categoria", "prioridad", "notas"])
    writer.writeheader()
    writer.writerows(filas)

tiempo = time.time() - inicio

print()
print("=" * 60)
print("REETIQUETADO COMPLETADO")
print("=" * 60)
print(f"Correos reclasificados: {procesados}")
print(f"Tiempo: {tiempo/60:.1f} minutos")
print()
print("Cambios de 'otro' hacia:")
for tipo, cantidad in cambios_tipo.items():
    print(f"  -> {tipo}: {cantidad}")
print()
print(f"Nuevo archivo: {ARCHIVO_SALIDA}")
print()
print("SIGUIENTE: en el notebook cambia la ruta a 'etiquetas_v2.csv' y vuelve a correr desde la celda 2.")