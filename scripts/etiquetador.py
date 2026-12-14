"""
etiquetador.py
Herramienta visual para etiquetar correos manualmente.
Guarda las etiquetas en un CSV incrementalmente (no pierdes nada si cierras).

Autor: Laura Vanegas - Proyecto PQR Teleconnect

Uso:
    streamlit run scripts/etiquetador.py
"""

import json
import pandas as pd
import streamlit as st
from pathlib import Path
import re
from html import unescape

# =============================================================
# CONFIGURACION
# =============================================================

CARPETA_CORREOS = Path(__file__).parent.parent / "datos" / "correos_crudos"
ARCHIVO_ETIQUETAS = Path(__file__).parent.parent / "datos" / "etiquetas.csv"

# Opciones de etiquetado
OPCIONES_TIPO = ["peticion", "queja", "otro"]
OPCIONES_CATEGORIA = [
    "sin_info",
    "retiro",
    "cambio_titular",
    "actualizacion_datos",
    "facturacion",
    "soporte_tecnico",
    "informativo",
    "spam_publicidad",
    "otro"
]
OPCIONES_PRIORIDAD = ["alta", "media", "baja"]

# =============================================================
# CONFIG DE PAGINA
# =============================================================

st.set_page_config(
    page_title="Etiquetador PQR Teleconnect",
    page_icon="📬",
    layout="wide"
)

# Estilos rosados
st.markdown("""
<style>
    .stButton > button {
        background-color: #E91E63;
        color: white;
        font-weight: bold;
        border-radius: 8px;
    }
    .stButton > button:hover {
        background-color: #C2185B;
    }
    h1 { color: #E91E63; }
    h2 { color: #880E4F; }
    .categoria-badge {
        background-color: #F8BBD0;
        color: #4A0E2E;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================
# FUNCIONES AUXILIARES
# =============================================================

def cargar_correos():
    """Carga todos los correos JSON de la carpeta."""
    archivos = sorted(CARPETA_CORREOS.glob("*.json"))
    correos = []
    for archivo in archivos:
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                correo = json.load(f)
                correo["_archivo"] = archivo.name
                correos.append(correo)
        except Exception:
            continue
    return correos

def cargar_etiquetas():
    """Carga el CSV de etiquetas si existe."""
    if ARCHIVO_ETIQUETAS.exists():
        return pd.read_csv(ARCHIVO_ETIQUETAS)
    return pd.DataFrame(columns=[
        "archivo", "asunto", "remitente", "fecha",
        "tipo", "categoria", "prioridad", "notas"
    ])

def guardar_etiqueta(datos):
    """Agrega o actualiza una etiqueta en el CSV."""
    df = cargar_etiquetas()
    # Eliminar version anterior si existe
    df = df[df["archivo"] != datos["archivo"]]
    # Agregar la nueva
    df = pd.concat([df, pd.DataFrame([datos])], ignore_index=True)
    df.to_csv(ARCHIVO_ETIQUETAS, index=False, encoding="utf-8")

def extraer_email(valor_from):
    """Extrae el email del campo from."""
    if isinstance(valor_from, dict):
        return valor_from.get("email", "desconocido")
    if isinstance(valor_from, list) and valor_from:
        p = valor_from[0]
        if isinstance(p, dict):
            return p.get("email", "desconocido")
    return "desconocido"

def obtener_cuerpo(correo):
    """Obtiene el texto del cuerpo del correo."""
    if "body" in correo:
        body = correo.get("body")
        if isinstance(body, dict):
            texto = body.get("text") or body.get("html") or ""
        else:
            texto = str(body) if body else ""
    else:
        texto = ""
    # Limpiar HTML basico
    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = unescape(texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto

# =============================================================
# INTERFAZ
# =============================================================

st.title("📬 Etiquetador de PQR Teleconnect")
st.caption("Herramienta para etiquetar correos manualmente y crear el dataset de entrenamiento")

# Cargar todo
correos = cargar_correos()
df_etiquetas = cargar_etiquetas()

if not correos:
    st.error(f"No se encontraron correos en {CARPETA_CORREOS}")
    st.stop()

# Lista de archivos ya etiquetados
archivos_etiquetados = set(df_etiquetas["archivo"].tolist()) if len(df_etiquetas) > 0 else set()

# Estado de sesion
if "indice_actual" not in st.session_state:
    # Buscar el primer correo sin etiquetar
    for i, c in enumerate(correos):
        if c["_archivo"] not in archivos_etiquetados:
            st.session_state.indice_actual = i
            break
    else:
        st.session_state.indice_actual = 0

# Sidebar con progreso
with st.sidebar:
    st.header("📊 Progreso")
    total = len(correos)
    etiquetados = len(archivos_etiquetados)
    pendientes = total - etiquetados
    
    st.metric("Total de correos", total)
    st.metric("Etiquetados", etiquetados)
    st.metric("Pendientes", pendientes)
    
    porcentaje = (etiquetados / total * 100) if total > 0 else 0
    st.progress(porcentaje / 100)
    st.caption(f"{porcentaje:.1f}% completo")
    
    st.divider()
    
    st.header("🔎 Navegacion")
    nuevo_indice = st.number_input(
        "Ir al correo numero:",
        min_value=1,
        max_value=total,
        value=st.session_state.indice_actual + 1,
        step=1
    )
    if st.button("Ir"):
        st.session_state.indice_actual = nuevo_indice - 1
        st.rerun()
    
    if st.button("Siguiente no etiquetado"):
        for i in range(st.session_state.indice_actual + 1, len(correos)):
            if correos[i]["_archivo"] not in archivos_etiquetados:
                st.session_state.indice_actual = i
                st.rerun()
                break
    
    st.divider()
    
    if len(df_etiquetas) > 0:
        st.header("📈 Distribucion")
        st.caption("Por tipo:")
        st.bar_chart(df_etiquetas["tipo"].value_counts())
        
        st.caption("Por categoria:")
        st.bar_chart(df_etiquetas["categoria"].value_counts())

# Correo actual
indice = st.session_state.indice_actual
correo = correos[indice]
archivo_actual = correo["_archivo"]

# Verificar si ya esta etiquetado
etiqueta_previa = None
if archivo_actual in archivos_etiquetados:
    fila = df_etiquetas[df_etiquetas["archivo"] == archivo_actual].iloc[0]
    etiqueta_previa = fila.to_dict()

# Mostrar el correo
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader(f"Correo {indice + 1} de {len(correos)}")
    
    if etiqueta_previa:
        st.success("✅ Ya etiquetado (puedes modificar)")
    
    # Metadatos
    remitente = extraer_email(correo.get("from"))
    asunto = correo.get("subject") or "(sin asunto)"
    fecha = correo.get("date", "sin fecha")
    
    st.markdown(f"**De:** {remitente}")
    st.markdown(f"**Asunto:** `{asunto}`")
    st.markdown(f"**Fecha:** {fecha}")
    
    st.divider()
    
    # Cuerpo
    cuerpo = obtener_cuerpo(correo)
    cuerpo_corto = cuerpo[:2000] + "..." if len(cuerpo) > 2000 else cuerpo
    st.text_area("Cuerpo del correo:", cuerpo_corto, height=400, disabled=True)

with col2:
    st.subheader("🏷️ Etiquetado")
    
    # Valores por defecto
    tipo_default = OPCIONES_TIPO.index(etiqueta_previa["tipo"]) if etiqueta_previa and etiqueta_previa["tipo"] in OPCIONES_TIPO else 0
    categoria_default = OPCIONES_CATEGORIA.index(etiqueta_previa["categoria"]) if etiqueta_previa and etiqueta_previa["categoria"] in OPCIONES_CATEGORIA else 0
    prioridad_default = OPCIONES_PRIORIDAD.index(etiqueta_previa["prioridad"]) if etiqueta_previa and etiqueta_previa["prioridad"] in OPCIONES_PRIORIDAD else 1
    notas_default = etiqueta_previa["notas"] if etiqueta_previa and pd.notna(etiqueta_previa.get("notas")) else ""
    
    tipo = st.radio("Tipo:", OPCIONES_TIPO, index=tipo_default, horizontal=True)
    categoria = st.selectbox("Categoria:", OPCIONES_CATEGORIA, index=categoria_default)
    prioridad = st.radio("Prioridad:", OPCIONES_PRIORIDAD, index=prioridad_default, horizontal=True)
    notas = st.text_area("Notas (opcional):", value=notas_default, height=100)
    
    st.divider()
    
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("💾 Guardar y siguiente", use_container_width=True):
            datos = {
                "archivo": archivo_actual,
                "asunto": asunto,
                "remitente": remitente,
                "fecha": str(fecha),
                "tipo": tipo,
                "categoria": categoria,
                "prioridad": prioridad,
                "notas": notas
            }
            guardar_etiqueta(datos)
            # Avanzar al siguiente
            if indice < len(correos) - 1:
                st.session_state.indice_actual = indice + 1
            st.rerun()
    
    with col_b:
        if st.button("⏭️ Saltar (sin guardar)", use_container_width=True):
            if indice < len(correos) - 1:
                st.session_state.indice_actual = indice + 1
            st.rerun()
    
    # Navegacion extra
    col_prev, col_next = st.columns(2)
    with col_prev:
        if st.button("⬅️ Anterior", use_container_width=True):
            if indice > 0:
                st.session_state.indice_actual = indice - 1
                st.rerun()
    with col_next:
        if st.button("➡️ Siguiente", use_container_width=True):
            if indice < len(correos) - 1:
                st.session_state.indice_actual = indice + 1
                st.rerun()

# =============================================================
# GUIA DE REFERENCIA (abajo)
# =============================================================

with st.expander("📖 Guia rapida de etiquetado"):
    st.markdown("""
    **TIPO:**
    - `peticion` → el cliente pide algo (retiro, cambio, actualizacion, informacion)
    - `queja` → el cliente se queja de algo (mal servicio, cobros errados, demoras)
    - `otro` → no es ni peticion ni queja (publicidad, spam, correos internos)
    
    **CATEGORIA:**
    - `sin_info` → correos donde faltan datos del titular
    - `retiro` → cancelacion del servicio
    - `cambio_titular` → cambio del dueño del contrato
    - `actualizacion_datos` → actualizar telefono, correo, direccion
    - `facturacion` → temas de pagos, facturas, cobros
    - `soporte_tecnico` → fallas de internet, TV, señal
    - `informativo` → solo informacion, no requiere accion
    - `spam_publicidad` → correos promocionales no relacionados
    - `otro` → no encaja en ninguna categoria
    
    **PRIORIDAD:**
    - `alta` → urgente, cerca al vencimiento SIC (<5 dias habiles), tono molesto, menciona la SIC
    - `media` → gestion estandar, trato normal
    - `baja` → consulta general, no urgente
    """)