import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import base64
from pathlib import Path
from datetime import date
from PIL import Image as _PIL_Image


# --- CARGA SEGURA DE RECURSOS ---
def cargar_icono(ruta: str):
    if Path(ruta).exists():
        return _PIL_Image.open(ruta)
    return "🏠"


@st.cache_data(show_spinner=False)
def img_base64(ruta: str) -> str:
    path = Path(ruta)
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


st.set_page_config(
    page_title="HomeFlow | Finanzas familiares",
    page_icon=cargar_icono("Omix.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)


# --- ESTILOS CSS MEJORADOS ---
st.markdown(
    """
    <style>
    :root {
        --hf-bg: #0B0E14;
        --hf-panel: #131824;
        --hf-card: #171D2B;
        --hf-border: #283144;
        --hf-text: #F3F4F6;
        --hf-muted: #94A3B8;
        --hf-purple: #A78BFA;
        --hf-purple-glow: rgba(167, 139, 250, 0.18);
        --hf-blue: #60A5FA;
        --hf-green: #34D399;
        --hf-red: #F87171;
    }

    .stApp {
        background: radial-gradient(circle at 15% 10%, #151B2B 0%, var(--hf-bg) 55%);
        color: var(--hf-text);
        font-variant-numeric: tabular-nums;
    }
    [data-testid="stHeader"] { background: rgba(11, 14, 20, 0.85); backdrop-filter: blur(8px); }
    [data-testid="stSidebar"] {
        background: #10141E;
        border-right: 1px solid var(--hf-border);
    }

    /* Banner superior */
    .hf-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: linear-gradient(135deg, rgba(23,29,43,0.95), rgba(19,24,36,0.85));
        border: 1px solid var(--hf-border);
        border-radius: 18px;
        padding: 1.1rem 1.5rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
    }
    .hf-brand { display: flex; align-items: center; gap: 1rem; }
    .hf-brand img { height: 4.2rem; width: auto; mix-blend-mode: screen; }
    .main-title {
        font-size: clamp(1.7rem, 3vw, 2.4rem);
        background: linear-gradient(90deg, #C4B5FD, #60A5FA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 850;
        letter-spacing: -0.8px;
        margin: 0;
        line-height: 1.1;
    }
    .sub-title { color: var(--hf-muted); font-size: 0.92rem; margin: 0.25rem 0 0 0; }
    .hf-badge {
        background: var(--hf-purple-glow);
        color: #DDD6FE;
        border: 1px solid rgba(167, 139, 250, 0.35);
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }

    /* Tarjetas KPI */
    [data-testid="stMetric"] {
        background: linear-gradient(160deg, #192030 0%, #131824 100%);
        border: 1px solid var(--hf-border);
        border-top: 3px solid var(--hf-purple);
        padding: 16px 18px;
        border-radius: 16px;
        min-height: 115px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #475569;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
        color: #CBD5E1 !important;
        font-size: 0.86rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] div {
        color: #FFFFFF !important;
        font-size: 1.65rem !important;
        font-weight: 800 !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: #121722;
        padding: 0.35rem;
        border-radius: 12px;
        border: 1px solid var(--hf-border);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.55rem 1.1rem;
        font-weight: 650;
        color: var(--hf-muted);
    }
    .stTabs [aria-selected="true"] {
        background: #1E2638 !important;
        color: #E9D5FF !important;
    }

    /* Botones y contenedores */
    div[data-testid="stExpander"] {
        background: #131824;
        border: 1px solid var(--hf-border);
        border-radius: 14px;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--hf-border);
        border-radius: 14px;
        overflow: hidden;
    }

    @media (max-width: 768px) {
        .hf-banner { flex-direction: column; align-items: flex-start; gap: 0.7rem; }
        [data-testid="stMetric"] { padding: 12px; min-height: 95px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def soles(valor: float) -> str:
    return f"S/ {valor:,.2f}"


# --- ESTADO INICIAL Y FUNCIONES DE BORRADO ---
CAMPOS_INGRESOS = [
    "ingreso_principal", "ingreso_secundario", "ingreso_extra",
    "bono_julio", "bono_diciembre"
]
CAMPOS_GASTOS = [
    "vivienda", "alimentacion", "servicios", "educacion",
    "transporte", "deudas", "varios", "gasto_marzo"
]
CAMPOS_PROYECCION = ["saldo_inicial", "tasa_anual", "volatilidad"]

DEFAULTS_EJEMPLO = {
    "ingreso_principal": 3200.0,
    "ingreso_secundario": 1200.0,
    "ingreso_extra": 0.0,
    "bono_julio": 3200.0,
    "bono_diciembre": 3200.0,
    "vivienda": 1100.0,
    "alimentacion": 950.0,
    "servicios": 320.0,
    "educacion": 450.0,
    "transporte": 280.0,
    "deudas": 350.0,
    "varios": 250.0,
    "gasto_marzo": 900.0,
    "saldo_inicial": 2500.0,
    "tasa_anual": 4.5,
    "volatilidad": 200.0,
}

for k, v in DEFAULTS_EJEMPLO.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "items_extra" not in st.session_state:
    st.session_state["items_extra"] = []  # Lista de dicts: {"id", "tipo", "nombre", "monto"}


def cb_cargar_ejemplo():
    for k, v in DEFAULTS_EJEMPLO.items():
        st.session_state[k] = v
    st.session_state["items_extra"] = []


def cb_borrar_todo():
    for k in DEFAULTS_EJEMPLO:
        st.session_state[k] = 0.0
    st.session_state["items_extra"] = []


def cb_borrar_ingresos():
    for k in CAMPOS_INGRESOS:
        st.session_state[k] = 0.0
    st.session_state["items_extra"] = [
        x for x in st.session_state["items_extra"] if x["tipo"] != "Ingreso"
    ]


def cb_borrar_gastos():
    for k in CAMPOS_GASTOS:
        st.session_state[k] = 0.0
    st.session_state["items_extra"] = [
        x for x in st.session_state["items_extra"] if x["tipo"] != "Gasto"
    ]


def eliminar_item_extra(item_id: str):
    st.session_state["items_extra"] = [
        x for x in st.session_state["items_extra"] if x["id"] != item_id
    ]


# --- ENCABEZADO ---
hoy = date.today()
_logo = img_base64("casa.png")
logo_html = f'<img src="data:image/png;base64,{_logo}" alt="HomeFlow">' if _logo else ""

st.markdown(
    f"""
    <div class="hf-banner">
        <div class="hf-brand">
            {logo_html}
            <div>
                <h1 class="main-title">HomeFlow</h1>
                <p class="sub-title">Planificador inteligente de liquidez y proyección familiar</p>
            </div>
        </div>
        <div class="hf-badge">Inicio: {hoy.strftime("%m/%Y")} · Monte Carlo</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --- SIDEBAR: CONTROLES Y BORRADO ---
st.sidebar.header("Configuración financiera")

col_top1, col_top2 = st.sidebar.columns(2)
col_top1.button("Cargar ejemplo", on_click=cb_cargar_ejemplo, use_container_width=True)
col_top2.button("🗑️ Borrar todo", on_click=cb_borrar_todo, use_container_width=True, type="secondary")

with st.sidebar.expander("Ingresos", expanded=True):
    ingreso_principal = st.number_input("Sueldo principal mensual (S/)", min_value=0.0, step=100.0, key="ingreso_principal")
    ingreso_secundario = st.number_input("Segundo sueldo mensual (S/)", min_value=0.0, step=100.0, key="ingreso_secundario")
    ingreso_extra = st.number_input("Otros ingresos mensuales (S/)", min_value=0.0, step=100.0, key="ingreso_extra")
    bono_julio = st.number_input("Bono / Gratificación julio (S/)", min_value=0.0, step=100.0, key="bono_julio")
    bono_diciembre = st.number_input("Bono / Gratificación diciembre (S/)", min_value=0.0, step=100.0, key="bono_diciembre")
    st.button("Limpiar ingresos a 0", on_click=cb_borrar_ingresos, use_container_width=True)

with st.sidebar.expander("Gastos", expanded=True):
    vivienda = st.number_input("Vivienda / Alquiler (S/)", min_value=0.0, step=50.0, key="vivienda")
    alimentacion = st.number_input("Alimentación (S/)", min_value=0.0, step=50.0, key="alimentacion")
    servicios = st.number_input("Servicios (luz, agua, internet) (S/)", min_value=0.0, step=50.0, key="servicios")
    educacion = st.number_input("Educación mensual (S/)", min_value=0.0, step=50.0, key="educacion")
    transporte = st.number_input("Transporte (S/)", min_value=0.0, step=50.0, key="transporte")
    deudas = st.number_input("Deudas / Préstamos (S/)", min_value=0.0, step=50.0, key="deudas")
    varios = st.number_input("Otros gastos mensuales (S/)", min_value=0.0, step=50.0, key="varios")
    gasto_marzo = st.number_input("Matrícula y útiles en marzo (S/)", min_value=0.0, step=100.0, key="gasto_marzo")
    st.button("Limpiar gastos a 0", on_click=cb_borrar_gastos, use_container_width=True)

# --- RUBROS PERSONALIZADOS (AGREGAR / BORRAR) ---
with st.sidebar.expander("Rubros personalizados (+ / 🗑️)", expanded=False):
    with st.form("form_nuevo_rubro", clear_on_submit=True):
        tipo_nuevo = st.selectbox("Tipo", ["Gasto", "Ingreso"])
        nombre_nuevo = st.text_input("Concepto", placeholder="Ej. Mascota, Freelance...")
        monto_nuevo = st.number_input("Monto mensual (S/)", min_value=0.0, step=20.0)
        agregar = st.form_submit_button("Agregar rubro", use_container_width=True)
        if agregar and nombre_nuevo.strip() and monto_nuevo > 0:
            st.session_state["items_extra"].append({
                "id": f"{len(st.session_state['items_extra'])}_{nombre_nuevo}_{np.random.randint(10000)}",
                "tipo": tipo_nuevo,
                "nombre": nombre_nuevo.strip(),
                "monto": float(monto_nuevo),
            })

    if st.session_state["items_extra"]:
        st.caption("Rubros activos (pulsa 🗑️ para borrar):")
        for item in st.session_state["items_extra"]:
            c_txt, c_del = st.columns([4, 1])
            signo = "+" if item["tipo"] == "Ingreso" else "-"
            c_txt.markdown(f"**{item['nombre']}** ({signo}{soles(item['monto'])})")
            c_del.button(
                "🗑️",
                key=f"del_{item['id']}",
                on_click=eliminar_item_extra,
                args=(item["id"],),
                help=f"Eliminar {item['nombre']}",
            )

with st.sidebar.expander("Saldo, rendimiento y riesgo", expanded=True):
    saldo_inicial = st.number_input("Saldo inicial (S/)", min_value=0.0, step=500.0, key="saldo_inicial")
    tasa_anual = st.slider("Rendimiento anual (%)", min_value=0.0, max_value=15.0, step=0.1, key="tasa_anual")
    volatilidad = st.slider("Imprevistos mensuales (± S/)", min_value=0.0, max_value=1500.0, step=50.0, key="volatilidad")
    horizonte = st.selectbox("Horizonte de proyección (meses)", [6, 12, 24, 36], index=1, key="horizonte")
    cantidad_simulaciones = st.selectbox("Escenarios simulados", [1000, 2000, 5000], index=1, key="cantidad_simulaciones")


# --- CÁLCULOS DE TOTALES ---
extras_ingresos = sum(x["monto"] for x in st.session_state["items_extra"] if x["tipo"] == "Ingreso")
extras_gastos = sum(x["monto"] for x in st.session_state["items_extra"] if x["tipo"] == "Gasto")

ingreso_total = ingreso_principal + ingreso_secundario + ingreso_extra + extras_ingresos
gasto_total = vivienda + alimentacion + servicios + educacion + transporte + deudas + varios + extras_gastos


# --- MOTOR FINANCIERO ---
NOMBRES_MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


@st.cache_data(show_spinner=False)
def calcular_proyeccion(
    saldo_inicial, ingreso, gasto, bono_julio, bono_diciembre,
    gasto_marzo, tasa_anual, volatilidad, horizonte, cantidad_simulaciones,
    mes_inicio, anio_inicio
):
    tasa_mensual = (1 + tasa_anual / 100) ** (1 / 12) - 1
    flujo_base = ingreso - gasto

    etiquetas_meses = ["Hoy"]
    eventos_mes = ["Saldo inicial"]

    saldo_base = np.zeros(horizonte + 1, dtype=float)
    saldo_sin_interes = np.zeros(horizonte + 1, dtype=float)
    saldo_base[0] = saldo_inicial
    saldo_sin_interes[0] = saldo_inicial

    rng = np.random.default_rng(42)
    escenarios = np.zeros((cantidad_simulaciones, horizonte + 1), dtype=float)
    escenarios[:, 0] = saldo_inicial

    for step in range(1, horizonte + 1):
        total_meses = (mes_inicio - 1) + step
        mes_cal = (total_meses % 12) + 1
        anio_cal = anio_inicio + (total_meses // 12)
        etiquetas_meses.append(f"{NOMBRES_MESES[mes_cal - 1]} {anio_cal}")

        flujo = flujo_base
        notas = []
        if mes_cal == 3 and gasto_marzo > 0:
            flujo -= gasto_marzo
            notas.append(f"-{soles(gasto_marzo)} escolar")
        if mes_cal == 7 and bono_julio > 0:
            flujo += bono_julio
            notas.append(f"+{soles(bono_julio)} bono jul")
        if mes_cal == 12 and bono_diciembre > 0:
            flujo += bono_diciembre
            notas.append(f"+{soles(bono_diciembre)} bono dic")

        eventos_mes.append(", ".join(notas) if notas else "Flujo regular")

        interes_base = max(saldo_base[step - 1], 0.0) * tasa_mensual
        saldo_base[step] = saldo_base[step - 1] + interes_base + flujo
        saldo_sin_interes[step] = saldo_sin_interes[step - 1] + flujo

        shocks = rng.normal(0, volatilidad, size=cantidad_simulaciones)
        intereses_sim = np.maximum(escenarios[:, step - 1], 0.0) * tasa_mensual
        escenarios[:, step] = escenarios[:, step - 1] + intereses_sim + flujo + shocks

    p10 = np.percentile(escenarios, 10, axis=0)
    p50 = np.percentile(escenarios, 50, axis=0)
    p90 = np.percentile(escenarios, 90, axis=0)
    prob_final_negativo = float(np.mean(escenarios[:, -1] < 0) * 100)
    prob_alguna_vez_negativo = float(np.mean(np.any(escenarios[:, 1:] < 0, axis=1)) * 100)

    return (
        etiquetas_meses, eventos_mes, saldo_base, p10, p50, p90,
        tasa_mensual, float(saldo_sin_interes[-1]),
        prob_final_negativo, prob_alguna_vez_negativo
    )


(
    etiquetas_meses, eventos_mes, saldo_base, p10, p50, p90,
    tasa_mensual, saldo_sin_intereses,
    prob_final_negativo, prob_alguna_vez_negativo
) = calcular_proyeccion(
    saldo_inicial, ingreso_total, gasto_total, bono_julio, bono_diciembre,
    gasto_marzo, tasa_anual, volatilidad, horizonte, cantidad_simulaciones,
    hoy.month, hoy.year
)

flujo_neto = ingreso_total - gasto_total
saldo_final = float(saldo_base[-1])
intereses_estimados = max(0.0, saldo_final - saldo_sin_intereses)
saldo_minimo = float(np.min(saldo_base))
idx_minimo = int(np.argmin(saldo_base))
fondo_emergencia = gasto_total * 3
tasa_ahorro = (flujo_neto / ingreso_total * 100) if ingreso_total > 0 else 0.0


# --- KPI PRINCIPALES ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ingresos mensuales", soles(ingreso_total))
c2.metric("Gastos mensuales", soles(gasto_total))
c3.metric(f"Saldo a {etiquetas_meses[-1]}", soles(saldo_final), delta=soles(saldo_final - saldo_inicial))
c4.metric("Ahorro mensual base", soles(flujo_neto), delta=f"{tasa_ahorro:.1f}% del ingreso")

if ingreso_total == 0 and gasto_total == 0 and saldo_inicial == 0:
    st.info("Todos los campos están en cero. Ingresa tus montos en el panel izquierdo o pulsa **Cargar ejemplo**.")
elif flujo_neto < 0:
    st.error(f"Déficit mensual base de {soles(abs(flujo_neto))}. Tus gastos recurrentes superan tus ingresos.")
elif flujo_neto == 0:
    st.warning("Tus ingresos y gastos recurrentes están equilibrados (S/ 0.00 de margen).")
else:
    st.success(f"Superávit mensual base de {soles(flujo_neto)} ({tasa_ahorro:.1f}% de ahorro antes de eventos estacionales).")


# --- PESTAÑAS ---
tab1, tab2, tab3 = st.tabs(["📈 Proyección", "📊 Presupuesto", "🛡️ Riesgo y liquidez"])

with tab1:
    figura = go.Figure()
    figura.add_trace(go.Scatter(
        x=etiquetas_meses + etiquetas_meses[::-1],
        y=np.concatenate([p90, p10[::-1]]),
        fill="toself",
        fillcolor="rgba(167, 139, 250, 0.16)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Rango probable (P10 - P90)",
        hoverinfo="skip",
    ))
    figura.add_trace(go.Scatter(
        x=etiquetas_meses, y=p50, mode="lines", name="Mediana (P50)",
        line=dict(color="#A78BFA", dash="dot", width=2.5),
    ))
    figura.add_trace(go.Scatter(
        x=etiquetas_meses, y=saldo_base, mode="lines+markers", name="Proyección base",
        line=dict(color="#60A5FA", width=3.5),
        marker=dict(size=7, color="#93C5FD", line=dict(width=1.5, color="#1E3A8A")),
    ))
    figura.add_hline(y=0, line_dash="dash", line_color="#F87171", annotation_text="Límite S/ 0")
    figura.update_layout(
        title=f"Evolución del saldo familiar ({etiquetas_meses[0]} – {etiquetas_meses[-1]})",
        xaxis_title="Periodo",
        yaxis_title="Saldo acumulado (S/)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=450,
        margin=dict(l=20, r=20, t=55, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(gridcolor="#283144", zerolinecolor="#F87171"),
    )
    st.plotly_chart(figura, use_container_width=True)

    tabla = pd.DataFrame({
        "Periodo": etiquetas_meses,
        "Eventos": eventos_mes,
        "Saldo base (S/)": np.round(saldo_base, 2),
        "Bajo P10 (S/)": np.round(p10, 2),
        "Mediana P50 (S/)": np.round(p50, 2),
        "Alto P90 (S/)": np.round(p90, 2),
    })
    st.subheader("Detalle mes a mes")
    st.dataframe(tabla, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Descargar proyección CSV",
        data=tabla.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"homeflow_proyeccion_{hoy.strftime('%Y%m')}.csv",
        mime="text/csv",
    )

with tab2:
    nombres_cat = ["Vivienda", "Alimentación", "Servicios", "Educación", "Transporte", "Deudas", "Varios"]
    montos_cat = [vivienda, alimentacion, servicios, educacion, transporte, deudas, varios]

    for x in st.session_state["items_extra"]:
        if x["tipo"] == "Gasto":
            nombres_cat.append(x["nombre"])
            montos_cat.append(x["monto"])

    categorias = pd.DataFrame({"Categoría": nombres_cat, "Monto": montos_cat})
    categorias_positivas = categorias[categorias["Monto"] > 0].copy()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Distribución de gastos")
        if not categorias_positivas.empty:
            grafico_gastos = px.pie(
                categorias_positivas, names="Categoría", values="Monto", hole=0.55,
                color_discrete_sequence=["#A78BFA", "#60A5FA", "#34D399", "#FBBF24", "#F472B6", "#FB7185", "#38BDF8", "#94A3B8"],
            )
            grafico_gastos.update_traces(textposition="inside", textinfo="percent+label")
            grafico_gastos.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                margin=dict(l=10, r=10, t=15, b=15),
                height=360,
            )
            st.plotly_chart(grafico_gastos, use_container_width=True)
        else:
            st.info("No hay gastos registrados.")

    with col2:
        st.subheader("Balance mensual")
        fig_bar = go.Figure(data=[
            go.Bar(
                x=["Ingresos", "Gastos", "Ahorro neto"],
                y=[ingreso_total, gasto_total, max(flujo_neto, 0)],
                marker_color=["#34D399", "#F87171", "#60A5FA"],
                text=[soles(ingreso_total), soles(gasto_total), soles(max(flujo_neto, 0))],
                textposition="auto",
            )
        ])
        fig_bar.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=15, b=15),
            height=360,
            yaxis=dict(gridcolor="#283144"),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("Desglose de gastos recurrentes")
    detalle_gastos = categorias.copy()
    detalle_gastos["% del Gasto"] = (
        (detalle_gastos["Monto"] / gasto_total * 100).round(1).astype(str) + "%"
        if gasto_total > 0 else "0.0%"
    )
    st.dataframe(detalle_gastos, use_container_width=True, hide_index=True)

with tab3:
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Saldo mínimo base", soles(saldo_minimo), delta=etiquetas_meses[idx_minimo], delta_color="off")
    r2.metric("Prob. terminar en rojo", f"{prob_final_negativo:.1f}%")
    r3.metric("Prob. caer en rojo algún mes", f"{prob_alguna_vez_negativo:.1f}%")
    r4.metric("Intereses ganados", soles(intereses_estimados))

    st.subheader("Progreso hacia fondo de emergencia (3 meses de gastos)")
    progreso = min(max(saldo_final / fondo_emergencia, 0.0), 1.0) if fondo_emergencia > 0 else 0.0
    st.progress(progreso)
    st.caption(
        f"Saldo proyectado final: **{soles(saldo_final)}** / Meta recomendada: **{soles(fondo_emergencia)}** "
        f"({progreso * 100:.0f}% completado)."
    )

    if saldo_minimo < 0:
        st.error(f"Alerta: la proyección base cae a {soles(saldo_minimo)} en {etiquetas_meses[idx_minimo]}.")
    elif saldo_minimo < fondo_emergencia:
        st.warning(f"Tu punto más bajo ({soles(saldo_minimo)} en {etiquetas_meses[idx_minimo]}) está por debajo de tu reserva ideal.")
    else:
        st.success(f"Liquidez sólida: tu saldo nunca baja de {soles(saldo_minimo)}.")

    with st.expander("Ver modelo matemático"):
        st.latex(r"S_m = S_{m-1} + \max(S_{m-1}, 0)\cdot r_m + I_m - G_m + E_m")
        st.caption(
            f"Simulación de {cantidad_simulaciones:,} trayectorias con ruido normal $\\varepsilon_m \\sim \\mathcal{{N}}(0, {volatilidad:.0f}^2)$ "
            f"y tasa efectiva mensual $r_m = {tasa_mensual * 100:.4f}\\%$."
        )

st.divider()
st.caption("HomeFlow · Planificador orientativo de liquidez familiar · Los resultados son simulaciones estadísticas.")
