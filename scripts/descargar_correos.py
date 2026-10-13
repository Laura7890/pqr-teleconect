"""
descargar_correos.py
Descarga hasta 500 correos del buzon de Hostinger
y los guarda como archivos JSON individuales en datos/correos_crudos.

Maneja paginacion automatica (la API devuelve maximo 100 por pagina).
Es seguro correrlo varias veces: no sobreescribe lo ya descargado.

Autor: Laura Vanegas - Proyecto PQR Teleconnect
"""

import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv

import hostinger_mail_api
from hostinger_mail_api.rest import ApiException

# =============================================================
# CONFIGURACION
# =============================================================

load_dotenv()

TOKEN = os.getenv("HOSTINGER_TOKEN")
MAILBOX_ID = os.getenv("MAILBOX_ID")

# Cuantos correos queremos descargar en total
META_TOTAL = 500

# Cuantos correos pedir por pagina (maximo que permite la API)
POR_PAGINA = 100

# Carpeta de la que leer (INBOX = Bandeja de entrada)
CARPETA = "INBOX"

# Pausa entre peticiones para no saturar la API (en segundos)
PAUSA = 0.5

# Carpeta destino
CARPETA_DESTINO = Path(__file__).parent.parent / "datos" / "correos_crudos"
CARPETA_DESTINO.mkdir(parents=True, exist_ok=True)

# =============================================================
# VALIDACIONES
# =============================================================

if not TOKEN or not MAILBOX_ID:
    print("ERROR: No se encontro el token o el mailbox ID en el archivo .env")
    exit(1)

print("=" * 60)
print("DESCARGADOR MASIVO DE CORREOS - TELECONNECT")
print("=" * 60)
print(f"Meta a descargar: {META_TOTAL} correos")
print(f"Carpeta a leer:   {CARPETA}")
print(f"Carpeta destino:  {CARPETA_DESTINO}")
print()

# =============================================================
# CONEXION Y DESCARGA
# =============================================================

configuration = hostinger_mail_api.Configuration(
    host="https://api.mail.hostinger.com",
    access_token=TOKEN
)

print("Conectando con Hostinger...")
print()

# Contador global
total_descargados = 0
total_guardados = 0
total_omitidos = 0
total_errores = 0
pagina_actual = 1

with hostinger_mail_api.ApiClient(configuration) as api_client:
    api_mensajes = hostinger_mail_api.MessagesApi(api_client)
    
    # Bucle de paginacion: seguir pidiendo paginas hasta llegar a la meta
    while total_descargados < META_TOTAL:
        
        print(f"--- Pagina {pagina_actual} ---")
        
        try:
            # Pedimos esta pagina
            respuesta = api_mensajes.list_messages(
                mailbox_resource_id=MAILBOX_ID,
                folder=CARPETA,
                per_page=POR_PAGINA,
                page=pagina_actual
            )
            
            correos = respuesta.data if hasattr(respuesta, 'data') else []
            
            # Si no hay mas correos, terminamos
            if len(correos) == 0:
                print(f"No hay mas correos. Fin de la descarga.")
                break
            
            print(f"Recibidos {len(correos)} correos en esta pagina")
            
            # =============================================================
            # GUARDAR CADA CORREO
            # =============================================================
            
            for correo in correos:
                total_descargados += 1
                numero_global = total_descargados
                
                try:
                    # Convertimos el objeto del SDK a diccionario
                    correo_dict = correo.to_dict() if hasattr(correo, 'to_dict') else dict(correo)
                    
                    # Nombre del archivo con numero global
                    nombre_archivo = f"correo_{numero_global:04d}.json"
                    ruta_archivo = CARPETA_DESTINO / nombre_archivo
                    
                    # Si ya existe, lo saltamos (asi no sobreescribimos trabajo previo)
                    if ruta_archivo.exists():
                        total_omitidos += 1
                        continue
                    
                    # Guardar como JSON bonito
                    with open(ruta_archivo, "w", encoding="utf-8") as f:
                        json.dump(correo_dict, f, indent=2, ensure_ascii=False, default=str)
                    
                    total_guardados += 1
                    
                    # Imprimir cada 10 para no llenar la pantalla
                    if numero_global % 10 == 0:
                        asunto = (correo_dict.get("subject") or "Sin asunto")[:40]
                        print(f"  [{numero_global:04d}] {asunto}")
                
                except Exception as e:
                    total_errores += 1
                    print(f"  [{numero_global:04d}] ERROR al guardar: {e}")
                
                # Si alcanzamos la meta, salimos
                if total_descargados >= META_TOTAL:
                    break
            
            # Pasar a la siguiente pagina
            pagina_actual += 1
            
            # Pausa cortita para no saturar la API
            time.sleep(PAUSA)
        
        except ApiException as e:
            print(f"ERROR en la pagina {pagina_actual}: status {e.status}")
            print(f"Razon: {e.reason}")
            # Esperar mas si fue un error de limite de tasa
            if e.status == 429:
                print("Limite de tasa alcanzado, esperando 10 segundos...")
                time.sleep(10)
                continue
            else:
                print("Deteniendo descarga por error.")
                break

# =============================================================
# RESUMEN FINAL
# =============================================================

print()
print("=" * 60)
print("RESUMEN FINAL")
print("=" * 60)
print(f"Correos procesados:            {total_descargados}")
print(f"Correos guardados nuevos:      {total_guardados}")
print(f"Correos omitidos (ya existian): {total_omitidos}")
print(f"Errores:                       {total_errores}")
print()
print(f"Archivos guardados en:")
print(f"  {CARPETA_DESTINO}")
print()

# Contar cuantos archivos hay en total en la carpeta
archivos_totales = len(list(CARPETA_DESTINO.glob("*.json")))
print(f"Total de archivos JSON en la carpeta: {archivos_totales}")
print()
print("Descarga completada.")