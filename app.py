import streamlit as st
import sqlite3
from datetime import datetime
import random

# ---------------------------
# CONFIGURACIÓN VISUAL
# ---------------------------
st.set_page_config(page_title="Sistema Seguridad SmartHome", layout="wide")

st.markdown("""
    <style>
    html, body, [class*="css"] {
        font-family: 'Trebuchet MS', sans-serif;
        background-color: #0f172a;
        color: #e2e8f0;
    }

    .stButton>button {
        background-color: #22c55e;
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: bold;
    }

    .stButton>button:hover {
        background-color: #16a34a;
    }

    .panel {
        background-color: #1e293b;
        padding: 20px;
        border-radius: 15px;
        margin-bottom: 20px;
    }

    </style>
""", unsafe_allow_html=True)

# ---------------------------
# BASE DE DATOS
# ---------------------------
conn = sqlite3.connect('smart.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS usuarios (
    username TEXT PRIMARY KEY,
    password TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT,
    descripcion TEXT,
    fecha TEXT
)
''')

conn.commit()

# Usuario diferente
cursor.execute("INSERT OR IGNORE INTO usuarios VALUES (?, ?)", ("gerencia", "12345"))
conn.commit()

# ---------------------------
# FUNCIONES
# ---------------------------
def registrar_evento(tipo, descripcion):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO eventos (tipo, descripcion, fecha) VALUES (?, ?, ?)",
                   (tipo, descripcion, fecha))
    conn.commit()

def login(usuario, password):
    cursor.execute("SELECT * FROM usuarios WHERE username=? AND password=?",
                   (usuario, password))
    return cursor.fetchone()

# ---------------------------
# LOGIN
# ---------------------------
if "auth" not in st.session_state:
    st.session_state.auth = False

if not st.session_state.auth:

    st.markdown("<h1 style='text-align:center;'>SmartHome Security</h1>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        usuario = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")

        if st.button("Acceder al sistema"):
            if login(usuario, password):
                st.session_state.auth = True
                registrar_evento("LOGIN", f"{usuario} ingresó")
                st.success("Bienvenido al sistema")
                st.rerun()
            else:
                st.error("Acceso denegado")
        st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# PANEL PRINCIPAL
# ---------------------------
else:

    st.markdown("<h1>SmartHome - Panel de control</h1>", unsafe_allow_html=True)

    if st.button("Cerrar sesión"):
        st.session_state.auth = False
        st.rerun()

    col1, col2 = st.columns(2)

    # ---------------------------
    # PUERTA
    # ---------------------------
    with col1:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Control de Puerta")

        if "puerta" not in st.session_state:
            st.session_state.puerta = False

        estado = "ABIERTA" if st.session_state.puerta else "CERRADA"
        st.write(f"Estado actual: **{estado}**")

        if st.button("Cambiar estado puerta"):
            st.session_state.puerta = not st.session_state.puerta
            registrar_evento("PUERTA", f"Puerta {estado}")

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------
    # MOVIMIENTO
    # ---------------------------
    with col2:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Sensor Movimiento")

        movimiento = random.choice([True, False])

        if movimiento:
            st.error("Movimiento detectado")
            registrar_evento("ALERTA", "Movimiento")
        else:
            st.success("Zona segura")

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------
    # HUMO
    # ---------------------------
    col3, col4 = st.columns(2)

    with col3:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Sensor de Humo")

        humo = random.choice([True, False, False])

        if humo:
            st.error("Alerta de incendio")
            registrar_evento("CRITICO", "Humo detectado")
        else:
            st.success("Sin humo")

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------
    # AMBIENTE
    # ---------------------------
    with col4:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Ambiente")

        temp = random.randint(20, 35)
        hum = random.randint(40, 80)

        st.metric("Temperatura", f"{temp} °C")
        st.metric("Humedad", f"{hum} %")

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------
    # HISTORIAL
    # ---------------------------
    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.subheader("Registro de Eventos")

    cursor.execute("SELECT * FROM eventos ORDER BY id DESC LIMIT 5")
    datos = cursor.fetchall()

    for d in datos:
        st.write(f"{d[3]} | {d[1]} | {d[2]}")

    st.markdown("</div>", unsafe_allow_html=True)
