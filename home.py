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

# --- ESTILOS CSS ---
st.markdown(
    """
    <style>
    :root {
        --hf-bg: #0E1117;
        --hf-panel: #171B27;
        --hf-border: #30384A;
        --hf-text: #F3F4F6;
        --hf-muted: #AAB4C5;
        --hf-purple: #A78BFA;
        --hf-blue: #60A5FA;
        --hf-green: #34D399;
    }
    .stApp { background: var(--hf-bg); color: var(--hf-text); }
    [data-testid="stHeader"] { background: rgba(14,17,23,.92); }
    [data-testid="stSidebar"] {
        background: #191B26;
        border-right: 1px solid var(--hf-border);
    }
    .hf-header {
        display: flex;
        align-items: center;
        gap: 1.2rem;
        margin-bottom: 1.2rem;
        padding-bottom: 0.8rem;
        border-bottom: 1px solid var(--hf-border);
    }
    .hf-header img {
        height: 4.5rem;
        width: auto;
        mix-blend-mode: screen;
    }
    .main-title {
        font-size: clamp(1.8rem, 3.5vw, 2.6rem);
        color: var(--hf-purple);
        font-weight: 850;
        letter-spacing: -1px;
        line-height: 1.1;
        margin: 0;
    }
    .sub-title { color: var(--hf-muted); font-size: 0.98rem; margin: 0.2rem 0 0 0; }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1B2030, #151925);
        border: 1px solid var(--hf-border);
        padding: 16px 18px;
        border-radius: 14px;
        min-height: 110px;
        box-shadow: 0 6px 20px rgba(0,0,0,.15);
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
        color: #C4B5FD !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] div {
        color: #F9FAFB !important;
        font-weight: 750 !important;
    }
    .stTabs [data-baseweb="tab-list"] { gap: .45rem; border-bottom: 1px solid var(--hf-border); }
    .stTabs [data-baseweb="tab"] { padding: .7rem 1rem; font-weight: 650; }
    .stTabs [aria-selected="true"] { color: var(--hf-purple) !important; }
    div[data-testid="stExpander"] { border: 1px solid var(--hf-border); border-radius: 12px; }
    div[data-testid="stDataFrame"] { border: 1px solid var(--hf-border); border-radius: 12px; overflow: hidden; }
    @media (max-width: 768px) {
        .hf-header { flex-direction: column; align-items: flex-start; gap: 0.5rem; }
        [data-testid="stMetric"] { padding: 12px; min-height: 95px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

def soles(valor: float) -> str:
    return f"S/ {valor:,.2f}"

# --- PRESETS DE ESTADO INICIAL (Evita pantalla vacía al entrar) ---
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

def cargar_preset(valores: dict):
    for k, v in valores.items():
        st.session_state[k] = v

# --- ENCABEZADO RESPONSIVO ---
_logo = img_base64("casa.png")
logo_html = f'<img src="data:image/png;base64,{_logo}" alt="HomeFlow">' if _logo else ""
st.markdown(
    f"""
    <div class="hf-header">
        {logo_html}
        <div>
            <h1 class="main-title">HomeFlow</h1>
            <p class="sub-title">Simulador de liquidez y proyección financiera familiar</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR ---
st.sidebar.header("Configuración financiera")

col_btn1, col_btn2 = st.sidebar.columns(2)
if col_btn1.button("Cargar ejemplo", use_container_width=True):
    cargar_preset(DEFAULTS_EJEMPLO)
    st.rerun()
if col_btn2.button("Limpiar a 0", use_container_width=True):
    cargar_preset({k: 0.0 for k in DEFAULTS_EJEMPLO})
    st.rerun()

with st.sidebar.expander("Ingresos", expanded=True):
    ingreso_principal = st.number_input("Sueldo principal mensual (S/)", min_value=0.0, step=100.0, key="ingreso_principal")
    ingreso_secundario = st.number_input("Segundo sueldo mensual (S/)", min_value=0.0, step=100.0, key="ingreso_secundario")
    ingreso_extra = st.number_input("Otros ingresos mensuales (S/)", min_value=0.0, step=100.0, key="ingreso_extra")
    bono_julio = st.number_input("Gratificación / Bono julio (S/)", min_value=0.0, step=100.0, key="bono_julio")
    bono_diciembre = st.number_input("Gratificación / Bono diciembre (S/)", min_value=0.0, step=100.0, key="bono_diciembre")

ingreso_total = ingreso_principal + ingreso_secundario + ingreso_extra

with st.sidebar.expander("Gastos", expanded=True):
    vivienda = st.number_input("Vivienda / Alquiler (S/)", min_value=0.0, step=50.0, key="vivienda")
    alimentacion = st.number_input("Alimentación (S/)", min_value=0.0, step=50.0, key="alimentacion")
    servicios = st.number_input("Servicios (luz, agua, internet) (S/)", min_value=0.0, step=50.0, key="servicios")
    educacion = st.number_input("Educación mensual (S/)", min_value=0.0, step=50.0, key="educacion")
    transporte = st.number_input("Transporte (S/)", min_value=0.0, step=50.0, key="transporte")
    deudas = st.number_input("Pago de deudas / cuotas (S/)", min_value=0.0, step=50.0, key="deudas")
    varios = st.number_input("Otros gastos mensuales (S/)", min_value=0.0, step=50.0, key="varios")
    gasto_marzo = st.number_input("Matrícula y útiles en marzo (S/)", min_value=0.0, step=100.0, key="gasto_marzo")

gasto_total = vivienda + alimentacion + servicios + educacion + transporte + deudas + varios

with st.sidebar.expander("Saldo, rendimiento y riesgo", expanded=True):
    saldo_inicial = st.number_input("Saldo inicial disponible (S/)", min_value=0.0, step=500.0, key="saldo_inicial")
    tasa_anual = st.slider("Rendimiento anual estimado (%)", min_value=0.0, max_value=15.0, step=0.1, key="tasa_anual")
    volatilidad = st.slider("Variabilidad / imprevistos (± S/ mes)", min_value=0.0, max_value=1500.0, step=50.0, key="volatilidad")
    horizonte = st.selectbox("Horizonte de proyección (meses)", [6, 12, 24, 36], index=1, key="horizonte")
    cantidad_simulaciones = st.selectbox("Escenarios Monte Carlo", [1000, 2000, 5000], index=1, key="cantidad_simulaciones")

# --- MOTOR FINANCIERO CON CALENDARIO REAL ---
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

        # Solo se generan intereses cuando el saldo previo es positivo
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

hoy = date.today()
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

# --- RESUMEN FINANCIERO ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ingresos mensuales", soles(ingreso_total))
c2.metric("Gastos mensuales", soles(gasto_total))
c3.metric(f"Saldo a {etiquetas_meses[-1]}", soles(saldo_final), delta=soles(saldo_final - saldo_inicial))
c4.metric("Ahorro mensual base", soles(flujo_neto), delta=f"{tasa_ahorro:.1f}% del ingreso")

if flujo_neto < 0:
    st.error(f"Déficit mensual base de {soles(abs(flujo_neto))}. Tus gastos recurrentes superan tus ingresos.")
elif flujo_neto == 0:
    st.warning("Tus ingresos y gastos recurrentes están en punto muerto (S/ 0.00 de margen).")
else:
    st.success(f"Superávit mensual base de {soles(flujo_neto)} ({tasa_ahorro:.1f}% de ahorro antes de eventos estacionales).")

with st.expander("Indicadores complementarios"):
    extra1, extra2, extra3 = st.columns(3)
    extra1.metric("Intereses acumulados estimados", soles(intereses_estimados))
    extra2.metric("Meta fondo de emergencia (3m)", soles(fondo_emergencia))
    extra3.metric("Tasa efectiva mensual", f"{tasa_mensual * 100:.3f}%")

# --- PESTAÑAS ---
tab1, tab2, tab3 = st.tabs(["Proyección", "Presupuesto", "Riesgo y modelo"])

with tab1:
    figura = go.Figure()
    figura.add_trace(go.Scatter(
        x=etiquetas_meses + etiquetas_meses[::-1],
        y=np.concatenate([p90, p10[::-1]]),
        fill="toself",
        fillcolor="rgba(124, 58, 237, 0.18)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Banda probable (P10 - P90)",
        hoverinfo="skip",
    ))
    figura.add_trace(go.Scatter(
        x=etiquetas_meses, y=p50, mode="lines", name="Mediana Monte Carlo (P50)",
        line=dict(color="#A78BFA", dash="dot", width=2.5),
    ))
    figura.add_trace(go.Scatter(
        x=etiquetas_meses, y=saldo_base, mode="lines+markers", name="Proyección base",
        line=dict(color="#60A5FA", width=3), marker=dict(size=6),
    ))
    figura.add_hline(y=0, line_dash="dash", line_color="#F87171", annotation_text="Línea de liquidez S/ 0")
    figura.update_layout(
        title=f"Evolución proyectada del saldo ({etiquetas_meses[0]} – {etiquetas_meses[-1]})",
        xaxis_title="Periodo",
        yaxis_title="Saldo acumulado (S/)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=460,
        margin=dict(l=20, r=20, t=60, b=35),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(gridcolor="#30384A", zerolinecolor="#F87171"),
    )
    st.plotly_chart(figura, use_container_width=True)

    tabla = pd.DataFrame({
        "Periodo": etiquetas_meses,
        "Eventos": eventos_mes,
        "Saldo base (S/)": np.round(saldo_base, 2),
        "Escenario bajo P10 (S/)": np.round(p10, 2),
        "Mediana P50 (S/)": np.round(p50, 2),
        "Escenario alto P90 (S/)": np.round(p90, 2),
    })
    st.subheader("Detalle mes a mes")
    st.dataframe(tabla, use_container_width=True, hide_index=True)
    st.download_button(
        "Descargar proyección (CSV)",
        data=tabla.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"homeflow_proyeccion_{hoy.strftime('%Y%m')}.csv",
        mime="text/csv",
    )

with tab2:
    col1, col2 = st.columns([1.15, 1])
    categorias = pd.DataFrame({
        "Categoría": ["Vivienda", "Alimentación", "Servicios", "Educación", "Transporte", "Deudas", "Varios"],
        "Monto": [vivienda, alimentacion, servicios, educacion, transporte, deudas, varios],
    })
    categorias_positivas = categorias[categorias["Monto"] > 0].copy()

    with col1:
        st.subheader("Distribución de gastos recurrentes")
        if not categorias_positivas.empty:
            grafico_gastos = px.pie(
                categorias_positivas, names="Categoría", values="Monto", hole=0.52,
                color_discrete_sequence=["#8B5CF6", "#60A5FA", "#34D399", "#FBBF24", "#F472B6", "#FB7185", "#94A3B8"],
            )
            grafico_gastos.update_traces(textposition="inside", textinfo="percent+label")
            grafico_gastos.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                margin=dict(l=10, r=10, t=20, b=20),
                height=380,
            )
            st.plotly_chart(grafico_gastos, use_container_width=True)
        else:
            st.info("Introduce gastos mayores que cero para visualizar la distribución.")

    with col2:
        st.subheader("Resumen anualizado")
        b1, b2 = st.columns(2)
        b1.metric("Ingresos recurrentes", soles(ingreso_total))
        b2.metric("Gastos recurrentes", soles(gasto_total))
        b1.metric("Bonos (Jul + Dic)", soles(bono_julio + bono_diciembre))
        b2.metric("Campaña escolar (Mar)", soles(gasto_marzo))

        if ingreso_total > 0:
            ratio_deuda = (deudas / ingreso_total) * 100
            st.caption(f"Carga de deuda sobre ingreso mensual: **{ratio_deuda:.1f}%** (recomendado: < 30%).")

        detalle_gastos = categorias.copy()
        detalle_gastos["% del Gasto"] = (
            (detalle_gastos["Monto"] / gasto_total * 100).round(1).astype(str) + "%"
            if gasto_total > 0 else "0.0%"
        )
        st.dataframe(detalle_gastos, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Diagnóstico de liquidez y estrés")
    r1, r2, r3 = st.columns(3)
    r1.metric("Saldo mínimo base", soles(saldo_minimo), delta=f"En {etiquetas_meses[idx_minimo]}", delta_color="off")
    r2.metric("Prob. terminar en rojo", f"{prob_final_negativo:.1f}%")
    r3.metric("Prob. caer en rojo algún mes", f"{prob_alguna_vez_negativo:.1f}%")

    if saldo_minimo < 0:
        st.error(f"Alerta de liquidez: la proyección base cae a {soles(saldo_minimo)} en {etiquetas_meses[idx_minimo]}.")
    elif saldo_minimo < fondo_emergencia:
        st.warning(f"Tu punto más bajo ({soles(saldo_minimo)} en {etiquetas_meses[idx_minimo]}) está por debajo de tu fondo de emergencia recomendado ({soles(fondo_emergencia)}).")
    else:
        st.success(f"Liquidez saludable: incluso en el punto más bajo ({etiquetas_meses[idx_minimo]}), mantienes {soles(saldo_minimo)}.")

    st.subheader("Formulación matemática")
    st.latex(r"S_m = S_{m-1} + \max(S_{m-1}, 0)\cdot r_m + I_m - G_m + E_m")
    st.caption(
        f"Simulación de {cantidad_simulaciones:,} trayectorias con ruido normal $\\varepsilon_m \\sim \\mathcal{{N}}(0, {volatilidad:.0f}^2)$ "
        f"y tasa efectiva mensual $r_m = {tasa_mensual * 100:.4f}\\%$."
    )

st.divider()
st.caption("HomeFlow · Planificador orientativo de liquidez familiar · Los resultados son simulaciones estadísticas.")
