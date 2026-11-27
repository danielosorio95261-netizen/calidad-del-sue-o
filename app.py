import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Dashboard Matrículas - Univ. Colegio Mayor de Cundinamarca",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLOR_BG = "#EBEBD8"
COLOR_PRIMARY = "#637545"
COLOR_DARK = "#455230"
COLOR_SECONDARY = "#9BA685"
PALETTE = [COLOR_DARK, COLOR_PRIMARY, COLOR_SECONDARY, "#7C8F5C", "#B4BF9E"]

st.markdown(
    f"""
    <style>
        .stApp {{ background-color: {COLOR_BG}; color: {COLOR_DARK}; }}
        [data-testid="stSidebar"] {{ background-color: {COLOR_DARK}; }}
        [data-testid="stSidebar"] * {{ color: {COLOR_BG} !important; }}
        h1, h2, h3, h4, p, label {{ color: {COLOR_DARK} !important; }}
        .stTabs [data-baseweb="tab-list"] {{ gap: 8px; }}
        .stTabs [data-baseweb="tab"] {{
            background-color: {COLOR_SECONDARY};
            color: {COLOR_DARK} !important;
            border-radius: 8px 8px 0 0;
            padding: 10px 16px;
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {COLOR_PRIMARY} !important;
            color: {COLOR_BG} !important;
        }}
        .resena-box {{
            background-color: #F5F5EA;
            border-left: 5px solid {COLOR_PRIMARY};
            padding: 15px 20px;
            border-radius: 6px;
            margin-top: 12px;
            color: {COLOR_DARK};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def limpiar_moneda(valor):
    if pd.isna(valor):
        return None
    texto = str(valor).strip().replace("$", "").replace(".", "").replace(" ", "")
    texto = texto.replace(",", ".")
    return pd.to_numeric(texto, errors="coerce")


def limpiar_smlmv(valor):
    if pd.isna(valor):
        return None
    coincidencia = re.search(r"[-+]?\d+(?:[,.]\d+)?", str(valor).replace(",", "."))
    return float(coincidencia.group()) if coincidencia else None


@st.cache_data
def cargar_datos():
    ruta = Path(__file__).resolve().parent / (
        "Valor_de_Matricula_-_Programas_Universidad_Colegio_Mayor_de_Cundinamarca_20261126 (1).csv"
    )
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo de datos: {ruta}")

    for encoding in ("utf-8-sig", "latin-1"):
        try:
            df = pd.read_csv(ruta, sep=None, engine="python", encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("No fue posible decodificar el archivo CSV.")

    df.columns = df.columns.str.strip()

    columnas = [
        "PROGRAMA",
        "NIVEL DE INGRESOS",
        "NIVEL DE INGRESO MAXIMO",
        "VALOR DE MATRICULA",
        "Valor en SMLMV",
    ]
    faltantes = [col for col in columnas if col not in df.columns]
    if faltantes:
        raise ValueError(
            "Faltan columnas requeridas: " + ", ".join(faltantes)
        )

    for col in ("PROGRAMA", "NIVEL DE INGRESOS", "NIVEL DE INGRESO MAXIMO"):
        df[col] = df[col].astype("string").str.strip()

    df["VALOR DE MATRICULA"] = df["VALOR DE MATRICULA"].map(limpiar_moneda)
    df["Valor en SMLMV"] = df["Valor en SMLMV"].map(limpiar_smlmv)
    return df


try:
    df = cargar_datos()
except Exception as exc:
    st.error(f"No fue posible cargar los datos: {exc}")
    st.stop()


st.sidebar.title("🎛️ Filtros")
df_filtrado = df.copy()

opciones = {}


def filtro_sidebar(columna, titulo, placeholder):
    global df_filtrado
    opciones = sorted(df_filtrado[columna].dropna().unique().tolist())
    seleccion = st.sidebar.multiselect(
        titulo,
        opciones,
        placeholder=placeholder,
        key=f"filtro_{columna}",
    )
    if seleccion:
        df_filtrado = df_filtrado[df_filtrado[columna].isin(seleccion)]
    return seleccion


filtro_sidebar("PROGRAMA", "1. PROGRAMA", "Todos los programas")
filtro_sidebar("NIVEL DE INGRESOS", "2. NIVEL DE INGRESOS", "Todos los niveles")
filtro_sidebar(
    "NIVEL DE INGRESO MAXIMO",
    "3. NIVEL DE INGRESO MAXIMO",
    "Todos los máximos",
)

opciones_matricula = sorted(
    df_filtrado["VALOR DE MATRICULA"].dropna().unique().tolist()
)
seleccion_matricula = st.sidebar.multiselect(
    "4. VALOR DE MATRICULA",
    opciones_matricula,
    format_func=lambda valor: f"${valor:,.0f}",
    placeholder="Todos los valores",
    key="filtro_matricula",
)
if seleccion_matricula:
    df_filtrado = df_filtrado[
        df_filtrado["VALOR DE MATRICULA"].isin(seleccion_matricula)
    ]

opciones_smlmv = sorted(
    df_filtrado["Valor en SMLMV"].dropna().unique().tolist()
)
seleccion_smlmv = st.sidebar.multiselect(
    "5. VALOR EN SMLMV",
    opciones_smlmv,
    format_func=lambda valor: f"{valor:,.2f} SMLMV",
    placeholder="Todos los SMLMV",
    key="filtro_smlmv",
)
if seleccion_smlmv:
    df_filtrado = df_filtrado[
        df_filtrado["Valor en SMLMV"].isin(seleccion_smlmv)
    ]

st.sidebar.markdown("---")
st.sidebar.metric("Registros Filtrados", f"{len(df_filtrado):,} de {len(df):,}")


st.title("🎓 Análisis de Valores de Matrícula")
st.markdown(
    "**Universidad Colegio Mayor de Cundinamarca** — "
    "Tablero interactivo de liquidación y estratificación socioeconómica."
)

with st.expander("📋 Ver / Ocultar Tabla Consolidada", expanded=False):
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

st.markdown("---")

if df_filtrado.empty:
    st.warning(
        "No hay registros que coincidan con los filtros seleccionados."
    )
    st.stop()


def estilizar_figura(fig, titulo):
    fig.update_layout(
        title=dict(text=titulo, font=dict(size=18, color=COLOR_DARK)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#F5F5EA",
        font=dict(color=COLOR_DARK, family="sans-serif"),
        margin=dict(l=30, r=30, t=60, b=40),
        xaxis=dict(gridcolor="#DCDCC6"),
        yaxis=dict(gridcolor="#DCDCC6"),
        legend=dict(
            bgcolor="rgba(235,235,216,0.8)",
            bordercolor=COLOR_SECONDARY,
            borderwidth=1,
        ),
    )
    return fig


tab1, tab2, tab3, tab4 = st.tabs([
    "Programa e ingreso",
    "Ingreso máximo",
    "Valor de matrícula",
    "Valor en SMLMV",
])

with tab1:
    cruce = (
        df_filtrado.groupby(["PROGRAMA", "NIVEL DE INGRESOS"], as_index=False)
        .agg(
            Matricula_Promedio=("VALOR DE MATRICULA", "mean"),
            Registros=("VALOR DE MATRICULA", "count"),
        )
    )
    col1, col2 = st.columns(2)

    with col1:
        matriz = cruce.pivot(
            index="PROGRAMA",
            columns="NIVEL DE INGRESOS",
            values="Matricula_Promedio",
        )
        fig = px.imshow(
            matriz,
            aspect="auto",
            color_continuous_scale=["#EBEBD8", "#637545", "#455230"],
            labels={"color": "Promedio"},
        )
        fig = estilizar_figura(fig, "Matrícula promedio por programa e ingreso")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            cruce,
            x="NIVEL DE INGRESOS",
            y="Matricula_Promedio",
            color="PROGRAMA",
            barmode="group",
            color_discrete_sequence=PALETTE,
            labels={
                "NIVEL DE INGRESOS": "Nivel de ingresos",
                "Matricula_Promedio": "Matrícula promedio",
            },
        )
        fig = estilizar_figura(fig, "Promedio por nivel de ingreso")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(cruce, use_container_width=True, hide_index=True)

with tab2:
    resumen = (
        df_filtrado.groupby("NIVEL DE INGRESO MAXIMO", as_index=False)
        .agg(
            Matricula_Promedio=("VALOR DE MATRICULA", "mean"),
            Registros=("VALOR DE MATRICULA", "count"),
        )
    )
    fig = px.bar(
        resumen,
        x="NIVEL DE INGRESO MAXIMO",
        y="Matricula_Promedio",
        color="Matricula_Promedio",
        color_continuous_scale=["#EBEBD8", "#637545", "#455230"],
        text="Matricula_Promedio",
        labels={"Matricula_Promedio": "Matrícula promedio"},
    )
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside")
    fig = estilizar_figura(fig, "Promedio por ingreso máximo")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    fig = px.histogram(
        df_filtrado,
        x="VALOR DE MATRICULA",
        color="PROGRAMA",
        nbins=20,
        color_discrete_sequence=PALETTE,
        labels={"VALOR DE MATRICULA": "Valor de matrícula ($ COP)"},
    )
    fig = estilizar_figura(fig, "Distribución del valor de matrícula")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    scatter = df_filtrado.dropna(
        subset=["Valor en SMLMV", "VALOR DE MATRICULA"]
    )
    if scatter.empty:
        st.warning("No hay datos válidos para mostrar el gráfico SMLMV.")
    else:
        fig = px.scatter(
            scatter,
            x="Valor en SMLMV",
            y="VALOR DE MATRICULA",
            color="NIVEL DE INGRESOS",
            size="Valor en SMLMV",
            hover_data=["PROGRAMA", "NIVEL DE INGRESO MAXIMO"],
            color_discrete_sequence=PALETTE,
            labels={
                "Valor en SMLMV": "Equivalente en SMLMV",
                "VALOR DE MATRICULA": "Valor de matrícula ($ COP)",
            },
        )
        fig = estilizar_figura(
            fig,
            "Relación entre SMLMV y valor de matrícula",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        """
        <div class="resena-box">
            <strong>📌 Reseña — Valor en SMLMV:</strong><br>
            Estandariza el costo de la matrícula en salarios mínimos mensuales,
            permitiendo comparar el esfuerzo salarial real por programa.
        </div>
        """,
        unsafe_allow_html=True,
    )
