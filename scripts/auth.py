import hashlib
import hmac
import json
from pathlib import Path

import streamlit as st

RUTA = Path("config/usuarios.json")


def hash_clave(clave, sal):
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), sal.encode(), 100_000).hex()


def verificar(usuario, clave):
    if not RUTA.exists():
        return None
    usuarios = json.loads(RUTA.read_text(encoding="utf-8"))
    info = usuarios.get(usuario)
    if not info:
        return None
    calculado = hash_clave(clave, info["sal"])
    return info["rol"] if hmac.compare_digest(calculado, info["hash"]) else None


def pedir_login():
    if "usuario" in st.session_state:
        return True
    st.markdown("## Iniciar sesión")
    with st.form("login"):
        u = st.text_input("Usuario")
        c = st.text_input("Contraseña", type="password")
        entrar = st.form_submit_button("Entrar")
    if entrar:
        rol = verificar(u.strip(), c)
        if rol:
            st.session_state["usuario"] = u.strip()
            st.session_state["rol"] = rol
            st.rerun()
        st.error("Usuario o contraseña incorrectos")
    return False


def boton_cerrar_sesion():
    if st.sidebar.button("Cerrar sesión"):
        st.session_state.clear()
        st.rerun()