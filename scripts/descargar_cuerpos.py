"""
descargar_cuerpos.py
Lee los 500 JSON existentes (que solo tienen metadatos),
y por cada uno pide a Hostinger el correo COMPLETO con cuerpo.
Actualiza los JSON agregandoles el campo 'body'.

Autor: Laura Vanegas - Proyecto PQR Teleconnect
"""

import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv

import hostinger_mail_api
from hostinger_mail_api.rest import ApiException

# ==================== CONFIGURACION ====================

load_dotenv()

TOKEN = os.getenv("HOSTINGER_TOKEN")
MAILBOX_ID = os.getenv("MAILBOX_ID")

CARPETA_CORREOS = Path(__file__).parent.parent / "datos" / "correos_crudos"

# Pausa entre llamadas para no saturar la API
PAUSA = 0.5

# ==================== VALIDACIONES ====================

if not TOKEN or not MAILBOX_ID:
    print("ERROR: no se encontro TOKEN o MAILBOX_ID en el archivo .env")
    exit(1)

print("=" * 60)
print("DESCARGA DE CUERPOS DE CORREO")
print("=" * 60)
print(f"Carpeta de correos: {CARPETA_CORREOS}")
print()

# ==================== CONEXION ====================

configuration = hostinger_mail_api.Configuration(
    host="https://api.mail.hostinger.com",
    access_token=TOKEN
)

# ==================== PROCESAR ====================

archivos = sorted(CARPETA_CORREOS.glob("*.json"))
print(f"Correos a actualizar: {len(archivos)}")
print()

con_cuerpo = 0
ya_tenian = 0
errores = 0
inicio = time.time()

with hostinger_mail_api.ApiClient(configuration) as api_client:
    api_mensajes = hostinger_mail_api.MessagesApi(api_client)
    
    for i, archivo in enumerate(archivos, 1):
        try:
            # Cargar el JSON actual
            with open(archivo, "r", encoding="utf-8") as f:
                correo = json.load(f)
            
            # Si ya tiene cuerpo, saltar
            if correo.get("body") or correo.get("text") or correo.get("html"):
                ya_tenian += 1
                continue
            
            uid = correo.get("uid")
            folder = correo.get("path", "INBOX")
            
            if not uid:
                print(f"  [{i:03d}/{len(archivos)}] Sin UID, saltado: {archivo.name}")
                errores += 1
                continue
            
            # Pedir el texto del correo (endpoint get_message_text)
            try:
                respuesta_texto = api_mensajes.get_message_text(
                    mailbox_resource_id=MAILBOX_ID,
                    folder=folder,
                    uid=uid
                )
                datos_texto = respuesta_texto.to_dict() if hasattr(respuesta_texto, 'to_dict') else dict(respuesta_texto)
            except Exception:
                datos_texto = {}
            
            # Pedir tambien el correo completo
            try:
                respuesta_completa = api_mensajes.get_message(
                    mailbox_resource_id=MAILBOX_ID,
                    folder=folder,
                    uid=uid
                )
                datos_completos = respuesta_completa.to_dict() if hasattr(respuesta_completa, 'to_dict') else dict(respuesta_completa)
            except Exception:
                datos_completos = {}
            
            # Combinar: tomar el cuerpo de donde venga
            cuerpo_texto = ""
            if datos_texto:
                # Buscar el texto en varias claves posibles
                for clave in ["text", "body", "content", "data"]:
                    valor = datos_texto.get(clave)
                    if isinstance(valor, dict):
                        for subclave in ["text", "value", "data"]:
                            if valor.get(subclave):
                                cuerpo_texto = valor.get(subclave)
                                break
                    elif isinstance(valor, str) and len(valor) > 20:
                        cuerpo_texto = valor
                        break
                    if cuerpo_texto:
                        break
            
            # Si del get_message vino body
            if not cuerpo_texto and datos_completos:
                body = datos_completos.get("body") or datos_completos.get("text") or datos_completos.get("html")
                if isinstance(body, dict):
                    cuerpo_texto = body.get("text") or body.get("html") or body.get("content") or ""
                elif isinstance(body, str):
                    cuerpo_texto = body
            
            # Guardar el cuerpo en el JSON
            correo["body"] = {"text": cuerpo_texto}
            # Guardamos tambien la respuesta completa por si acaso
            correo["_api_completa"] = datos_completos
            correo["_api_texto"] = datos_texto
            
            with open(archivo, "w", encoding="utf-8") as f:
                json.dump(correo, f, indent=2, ensure_ascii=False, default=str)
            
            if cuerpo_texto and len(cuerpo_texto) > 30:
                con_cuerpo += 1
                if i % 10 == 0:
                    preview = cuerpo_texto[:60].replace("\n", " ")
                    print(f"  [{i:03d}/{len(archivos)}] OK ({len(cuerpo_texto)} chars) | {preview}...")
            else:
                errores += 1
                print(f"  [{i:03d}/{len(archivos)}] Cuerpo vacio: {archivo.name}")
            
            time.sleep(PAUSA)
        
        except ApiException as e:
            errores += 1
            print(f"  [{i:03d}/{len(archivos)}] API error {e.status}: {archivo.name}")
            if e.status == 429:
                print("    Rate limit, esperando 10 segundos...")
                time.sleep(10)
        except Exception as e:
            errores += 1
            print(f"  [{i:03d}/{len(archivos)}] Error: {e}")

tiempo = time.time() - inicio

print()
print("=" * 60)
print("RESUMEN FINAL")
print("=" * 60)
print(f"Correos con cuerpo agregado: {con_cuerpo}")
print(f"Correos que ya tenian cuerpo: {ya_tenian}")
print(f"Errores:                     {errores}")
print(f"Tiempo total:                {tiempo/60:.1f} minutos")
print()
print("SIGUIENTE PASO: vuelve al notebook y corre de nuevo desde la celda que carga los correos.")