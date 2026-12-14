import json
from pathlib import Path

import pandas as pd
import streamlit as st


from validador import cargar_clientes, obtener_remitente, validar_remitente
from extractor_ner import extraer_datos
from generador_borrador import generar_borrador
from cuerpo import obtener_cuerpo
from auth import pedir_login, boton_cerrar_sesion
from predicciones import cargar_base, pronostico_volumen, riesgo_sic, riesgo_activo
from config import fecha_referencia

st.set_page_config(page_title="Gestión PQR - Teleconnect", layout="wide")

CARPETA = Path("datos/correos_crudos")

# ---------- Estilo rosado ----------
st.markdown("""
<style>
    .stApp { background-color: #FFF5F8; }
    section[data-testid="stSidebar"] { background-color: #F8BBD0; }
    .encabezado {
        background-color: #E91E63; color: white;
        padding: 18px 24px; border-radius: 12px; margin-bottom: 20px;
    }
    .tarjeta {
        background-color: white; border-left: 6px solid #E91E63;
        padding: 16px; border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }
    .tarjeta h4 { margin: 0; color: #880E4F; font-size: 14px; }
    .tarjeta p { margin: 6px 0 0 0; font-size: 28px; font-weight: bold; color: #E91E63; }
</style>
""", unsafe_allow_html=True)

# ---------- Login ----------
if not pedir_login():
    st.stop()

st.sidebar.write(f"Sesión: **{st.session_state['usuario']}** ({st.session_state['rol']})")
boton_cerrar_sesion()


# ---------- Carga de datos ----------
@st.cache_data
def cargar_etiquetas():
    base = pd.read_csv("datos/etiquetas_v2.csv")
    ruta_nuevos = Path("datos/procesados.csv")
    if ruta_nuevos.exists():
        nuevos = pd.read_csv(ruta_nuevos)
        base = pd.concat([base, nuevos]).drop_duplicates("archivo", keep="last")
    return base


@st.cache_data
def cargar_tabla_clientes():
    df_clientes, _ = cargar_clientes()
    return df_clientes


def leer_correo_json(archivo):
    ruta = CARPETA / archivo
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text(encoding="utf-8"))


df = cargar_etiquetas()

# ---------- Menú lateral ----------
pagina = st.sidebar.radio("Pantalla", ["Principal", "Detalle del correo", "Predicciones"])

if st.session_state["rol"] == "admin":
    if st.sidebar.button("Procesar correos nuevos"):
        from main import procesar_nuevos
        with st.spinner("Procesando correos..."):
            n = procesar_nuevos()
        st.cache_data.clear()
        st.sidebar.success(f"{n} correos procesados. Recarga la página (F5).")

# ---------- Encabezado ----------
st.markdown(
    '<div class="encabezado"><h2 style="margin:0">Dashboard de PQR</h2>'
    '<span>Gestión de correos del buzón</span></div>',
    unsafe_allow_html=True,
)

# =====================================================
# PANTALLA PRINCIPAL
# =====================================================
if pagina == "Principal":
    st.sidebar.subheader("Filtros")
    cats = sorted(df["categoria"].dropna().unique())
    tipos = sorted(df["tipo"].dropna().unique())
    prios = sorted(df["prioridad"].dropna().unique())

    sel_cat = st.sidebar.multiselect("Categoría", cats, default=cats)
    sel_tipo = st.sidebar.multiselect("Tipo", tipos, default=tipos)
    sel_prio = st.sidebar.multiselect("Prioridad", prios, default=prios)

    filtrado = df[
        df["categoria"].isin(sel_cat)
        & df["tipo"].isin(sel_tipo)
        & df["prioridad"].isin(sel_prio)
    ]

    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="tarjeta"><h4>Correos filtrados</h4><p>{len(filtrado)}</p></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="tarjeta"><h4>Peticiones</h4><p>{(filtrado["tipo"] == "peticion").sum()}</p></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="tarjeta"><h4>Quejas</h4><p>{(filtrado["tipo"] == "queja").sum()}</p></div>', unsafe_allow_html=True)

    st.divider()

    st.subheader("Correos pendientes")
    st.dataframe(
        filtrado[["archivo", "fecha", "remitente", "asunto", "tipo", "categoria", "prioridad"]],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Distribución por categoría")
    st.bar_chart(filtrado["categoria"].value_counts(), color="#E91E63")

# =====================================================
# PANTALLA DE DETALLE
# =====================================================
elif pagina == "Detalle del correo":
    archivo = st.sidebar.selectbox("Correo", df["archivo"].tolist())
    fila = df[df["archivo"] == archivo].iloc[0]
    datos_json = leer_correo_json(archivo)
    cuerpo = obtener_cuerpo(datos_json)

    col_izq, col_der = st.columns(2)

    with col_izq:
        st.subheader("Correo original")
        st.write(f"**Asunto:** {fila['asunto']}")
        st.write(f"**De:** {fila['remitente']}")
        st.write(f"**Fecha:** {fila['fecha']}")
        st.text_area("Cuerpo del correo", cuerpo, height=400, disabled=True)

    with col_der:
        st.subheader("Análisis IA")
        st.write(f"**Tipo:** {fila['tipo']}  |  **Categoría:** {fila['categoria']}  |  **Prioridad:** {fila['prioridad']}")

        df_clientes = cargar_tabla_clientes()
        direccion = obtener_remitente(datos_json)
        validacion = validar_remitente(direccion, df_clientes)
        if validacion["valido"]:
            st.success("Remitente validado: está en el Excel de clientes")
        else:
            st.warning("Remitente no encontrado en el Excel de clientes")

        extraidos = extraer_datos(cuerpo)
        st.write("**Datos detectados:**")
        st.write(f"- Nombre: {extraidos['nombre'] or 'No detectado'}")
        st.write(f"- Cédula: {extraidos['cedula'] or 'No detectada'}")
        st.write(f"- Teléfono: {extraidos['telefono'] or 'No detectado'}")

        st.divider()
        st.subheader("Borrador de respuesta")

        clave = f"borrador_{archivo}"
        if clave not in st.session_state:
            datos_cliente = {k: v for k, v in {
                "nombre": extraidos["nombre"],
                "telefono": extraidos["telefono"],
            }.items() if v}
            try:
                resultado = generar_borrador(fila["categoria"], datos_cliente=datos_cliente)
                st.session_state[clave] = resultado["texto"]
            except Exception:
                st.session_state[clave] = "No hay plantilla para esta categoría. Escribe la respuesta aquí."

        texto_editado = st.text_area("Puedes editar el borrador", key=clave, height=350)

        st.download_button(
            "Descargar borrador (.txt)",
            data=texto_editado,
            file_name=f"borrador_{archivo}.txt",
            mime="text/plain",
        )
    
# =====================================================
# PANTALLA DE PREDICCIONES
# =====================================================
elif pagina == "Predicciones":
    from predicciones import cargar_base, pronostico_volumen, riesgo_activo

    base = cargar_base()
    serie, pron, r2, pendiente = pronostico_volumen(base)

    st.subheader("KPI 17 · Pronóstico de volumen de correos")
    c1, c2, c3 = st.columns(3)
    c1.metric("Tendencia", f"{pendiente:+.2f} correos/día")
    c2.metric("R² del ajuste", f"{r2:.2f}")
    c3.metric("Pronóstico próximos 7 días", f"{pron.sum():.0f}")

    grafico = pd.concat([serie.rename("Real"), pron.rename("Pronóstico")], axis=1)
    st.line_chart(grafico, color=["#E91E63", "#880E4F"])

    st.divider()
    st.subheader("KPI 16 · Riesgo de vencimiento SIC")
    st.caption(f"Fecha de referencia: {fecha_referencia(base):%d/%m/%Y} (según config.py)")

    activos, historicos = riesgo_activo(base)
    resumen = activos["riesgo"].value_counts()
    r1, r2_, r3, r4 = st.columns(4)
    r1.metric("Rojo", int(resumen.get("Rojo", 0)))
    r2_.metric("Amarillo", int(resumen.get("Amarillo", 0)))
    r3.metric("Verde", int(resumen.get("Verde", 0)))
    r4.metric("Históricos (fuera de ventana)", historicos)

    st.dataframe(
        activos.sort_values("dias_restantes").head(50),
        use_container_width=True,
        hide_index=True,
    )
