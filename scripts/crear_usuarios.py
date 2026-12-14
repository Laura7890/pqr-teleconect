"""
crear_usuarios.py
Crea los dos usuarios: jefa (admin) y empleada (usuario).
Las contraseñas se guardan con hash, no en texto plano.
"""
import getpass
import hashlib
import json
import os
from pathlib import Path

RUTA = Path("config/usuarios.json")


def hash_clave(clave, sal):
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), sal.encode(), 100_000).hex()


usuarios = {}
for nombre, rol in [("jefa", "admin"), ("empleada", "usuario")]:
    clave = input(f"Contraseña para {nombre}: ")
    sal = os.urandom(16).hex()
    usuarios[nombre] = {"rol": rol, "sal": sal, "hash": hash_clave(clave, sal)}

RUTA.parent.mkdir(exist_ok=True)
RUTA.write_text(json.dumps(usuarios, indent=2), encoding="utf-8")
print("Usuarios creados en config/usuarios.json")