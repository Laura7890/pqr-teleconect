"""
test_api.py
Prueba simple de la API de Hostinger.
"""

import os
from dotenv import load_dotenv

import hostinger_mail_api
from hostinger_mail_api.rest import ApiException

load_dotenv()

TOKEN = os.getenv("HOSTINGER_TOKEN")
MAILBOX_ID = os.getenv("MAILBOX_ID")

configuration = hostinger_mail_api.Configuration(
    host="https://api.mail.hostinger.com",
    access_token=TOKEN
)

print("Conectando con Hostinger...")

with hostinger_mail_api.ApiClient(configuration) as api_client:
    api_mensajes = hostinger_mail_api.MessagesApi(api_client)
    
    try:
        respuesta = api_mensajes.list_messages(
            mailbox_resource_id=MAILBOX_ID,
            folder="INBOX"
        )
        correos = respuesta.data if hasattr(respuesta, 'data') else []
        print(f"Conexion OK. Correos recibidos: {len(correos)}")
    except ApiException as e:
        print(f"ERROR {e.status}: {e.reason}")