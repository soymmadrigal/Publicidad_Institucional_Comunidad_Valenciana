import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from typing import List, Dict, Tuple

# ==================================
# Config
# ==================================
st.set_page_config(
    page_title="Publicidad Institucional (Comunitat Valenciana) · Transparencia",
    layout="wide",
)

st.markdown(
    """
<style>
.main { background-color: #ffffff; }
div[data-testid="metric-container"] {
    background-color: #ffffff;
    border: none;
    border-bottom: 1px solid #f0f0f0;
    padding: 10px 0px;
    border-radius: 0px;
    box-shadow: none;
}
</style>
""",
    unsafe_allow_html=True,
)

# Archivos (se espera que estén junto a la app en el repo)
PARQUET_PATH = Path("publicidad-institucional-valencia.parquet")

PASTEL = ["#85a9c2", "#9bb39b", "#d9b99b", "#c29191", "#b3a2c2", "#a2c2c2"]
TEXT_COLOR = "#333333"
GRID_COLOR = "#f0f0f0"

# Factores IPC España (Base 2024=1.0)
# Aproximados según cierre de año
IPC_FACTORS = {
    "2019": 1.18, # Acumulado aprox 2019-2024
    "2020": 1.18,
    "2021": 1.14,
    "2022": 1.07,
    "2023": 1.03,
    "2024": 1.00,
}

def apply_minimal_layout(fig):
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(color=TEXT_COLOR, size=12),
        margin=dict(l=20, r=20, t=60, b=20),
        xaxis=dict(showgrid=True, gridcolor=GRID_COLOR, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor=GRID_COLOR, zeroline=False),
        separators=",.", # Decimal as comma, thousands as dot
    )
    return fig

# Columnas que priorizamos en tabla (si existen)
PREFERRED = [
    "Año",
    "Tipo de Organismo",
    "Entidad",
    "Tipo de medio",
    "Medio de comunicación",
    "Importe sin IVA",
]

# ==================================
# i18n (Castellano / Valencià)
# ==================================
LANGS = {
    "es": "Castellano",
    "va": "Valencià",
}

T: Dict[str, Dict[str, str]] = {
    "es": {
        "app_title": "📊 Transparencia · Publicidad Institucional (Comunitat Valenciana)",
        "disclaimer_title": "**Descargo (transparencia):**",
        "disclaimer_body": "Esta aplicación es una visualización independiente construida a partir de datos públicos.",
        "filters": "🔍 Filtros",
        "lang_label": "Idioma",
        "years": "Año",
        "org_type": "Tipo de Organismo",
        "entity": "Entidad",
        "media_type": "Tipo de medio",
        "media_name": "Medio de comunicación",
        "amount_range": "Rango de Importe (€) [sin IVA]",
        "showing": "Visualizando",
        "all": "Todos",
        "kpi_total": "Gasto Total (sin IVA)",
        "kpi_avg": "Inversión Media",
        "kpi_n_media": "Nº de Medios",
        "kpi_rows": "Registros",
        "kpi_top_conc": "Concentración Top Medio",
        "chart_by_media_type": "Gasto por Tipo de medio",
        "chart_top_media": "Top 10 Medios (Inversión)",
        "chart_by_entity": "Gasto por Entidad (Top 15)",
        "chart_evolution": "Evolución anual: Nominal vs Real (Base 2024)",
        "nominal": "Nominal",
        "real": "Real (Ajustado IPC)",
        "no_data": "No hay datos para mostrar con los filtros actuales.",
        "downloads": "⬇️ Descargas (auditoría y reutilización)",
        "dl_filtered": "Descargar datos filtrados (CSV)",
        "dl_ranking_media": "Descargar ranking medios (CSV)",
        "dl_ranking_entity": "Descargar ranking entidades (CSV)",
        "table_title": "📋 Listado de Registros (filtrado)",
        "table_note": "Nota: En la tabla, el importe se muestra formateado para lectura humana. Los cálculos y gráficos usan el importe numérico.",
        "load_error": "No se pudo cargar el dataset. Revisa que el Parquet esté en el repo y el nombre sea correcto.",
    },
    "va": {
        "app_title": "📊 Transparència · Publicitat Institucional (Comunitat Valenciana)",
        "disclaimer_title": "**Avís (transparència):**",
        "disclaimer_body": "Aquesta aplicació és una visualització independent construïda a partir de dades públiques.",
        "filters": "🔍 Filtres",
        "lang_label": "Llengua",
        "years": "Any",
        "org_type": "Tipus d'organisme",
        "entity": "Entitat",
        "media_type": "Tipus de mitjà",
        "media_name": "Mitjà de comunicació",
        "amount_range": "Rang d'import (€) [sense IVA]",
        "showing": "Visualitzant",
        "all": "Tots",
        "kpi_total": "Despesa total (sense IVA)",
        "kpi_avg": "Inversió mitjana",
        "kpi_n_media": "Núm. de mitjans",
        "kpi_rows": "Registres",
        "kpi_top_conc": "Concentració Top mitjà",
        "chart_by_media_type": "Despesa per tipus de mitjà",
        "chart_top_media": "Top 10 mitjans (Inversió)",
        "chart_by_entity": "Despesa per entitat (Top 15)",
        "chart_evolution": "Evolució anual: Nominal vs Real (Base 2024)",
        "nominal": "Nominal",
        "real": "Real (Ajustat IPC)",
        "no_data": "No hi ha dades per a mostrar amb els filtres actuals.",
        "downloads": "⬇️ Descàrregues (auditoria i reutilització)",
        "dl_filtered": "Descarregar dades filtrades (CSV)",
        "dl_ranking_media": "Descarregar rànquing mitjans (CSV)",
        "dl_ranking_entity": "Descarregar rànquing entitats (CSV)",
        "table_title": "📋 Llistat de registres (filtrat)",
        "table_note": "Nota: A la taula, l'import es mostra formatat per a lectura humana. Els càlculs i gràfics usen l'import numèric.",
        "load_error": "No s'ha pogut carregar el dataset. Revisa que el Parquet estiga al repo i el nom siga correcte.",
    },
}


def get_lang() -> str:
    """Devuelve 'es' o 'va'. Por defecto: 'es'."""
    if "lang" not in st.session_state:
        st.session_state["lang"] = "es"
    return st.session_state["lang"]


def tr(key: str) -> str:
    lang = get_lang()
    return T.get(lang, T["es"]).get(key, key)


# ==================================
# Helpers
# ==================================
def fmt_eur(x: float | int, decimals: int = 2) -> str:
    """Formato europeo: 12.345,67 €"""
    try:
        n = float(x)
        s = f"{n:,.{decimals}f}"
        # s usa coma como miles y punto como decimal -> invertimos
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{s} €"
    except Exception:
        s = f"{0:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{s} €"


def multiselect_filter(label: str, series: pd.Series, default_all: bool = False) -> List[str]:
    if series is None or series.empty:
        return []
    opts = sorted([x for x in series.dropna().unique().tolist() if str(x).strip() != ""])
    default = opts if (default_all and len(opts) <= 25) else []
    return st.sidebar.multiselect(label, opts, default=default)


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


@st.cache_data(show_spinner=False, ttl=3600)
def load_data(parquet_path: str) -> pd.DataFrame:
    df = pd.read_parquet(parquet_path)

    # Tipos seguros
    if "Importe sin IVA" not in df.columns:
        df["Importe sin IVA"] = 0.0

    df["Importe sin IVA"] = pd.to_numeric(df["Importe sin IVA"], errors="coerce").fillna(0.0)

    if "Año" in df.columns:
        df["Año"] = df["Año"].astype(str).str.strip()
    else:
        df["Año"] = ""

    # Categories para rendimiento
    for c in ["Año", "Tipo de Organismo", "Entidad", "Tipo de medio", "Medio de comunicación"]:
        if c in df.columns:
            nun = df[c].nunique(dropna=True)
            if 0 < nun <= 8000:
                df[c] = df[c].astype("category")

    return df


# ==================================
# Sidebar: language
# ==================================
st.sidebar.header("🌐")
lang_name = st.sidebar.radio(
    tr("lang_label"),
    options=[LANGS["es"], LANGS["va"]],
    index=0 if get_lang() == "es" else 1,
)
st.session_state["lang"] = "es" if lang_name == LANGS["es"] else "va"

# ==================================
# Load
# ==================================
if not PARQUET_PATH.exists():
    st.error(tr("load_error"))
    st.stop()

try:
    df = load_data(str(PARQUET_PATH))
except Exception as e:
    st.error(tr("load_error"))
    st.code(str(e))
    st.stop()

# ==================================
# Header + descargo
# ==================================
st.title(tr("app_title"))

st.markdown(f"{tr('disclaimer_title')} {tr('disclaimer_body')}")

# ==================================
# Sidebar filtros
# ==================================
st.sidebar.header(tr("filters"))

f_years = multiselect_filter(tr("years"), df["Año"], default_all=True) if "Año" in df.columns else []
f_orgtype = multiselect_filter(tr("org_type"), df["Tipo de Organismo"]) if "Tipo de Organismo" in df.columns else []
f_entity = multiselect_filter(tr("entity"), df["Entidad"]) if "Entidad" in df.columns else []
f_media_type = multiselect_filter(tr("media_type"), df["Tipo de medio"]) if "Tipo de medio" in df.columns else []
f_media_name = multiselect_filter(tr("media_name"), df["Medio de comunicación"]) if "Medio de comunicación" in df.columns else []

min_imp = float(df["Importe sin IVA"].min()) if len(df) else 0.0
max_imp = float(df["Importe sin IVA"].max()) if len(df) else 0.0
rango = st.sidebar.slider(
    tr("amount_range"),
    min_value=float(min_imp),
    max_value=float(max_imp),
    value=(float(min_imp), float(max_imp)),
)

# ==================================
# Filtrado
# ==================================
mask = pd.Series(True, index=df.index)

if f_years and "Año" in df.columns:
    mask &= df["Año"].isin(f_years)
if f_orgtype and "Tipo de Organismo" in df.columns:
    mask &= df["Tipo de Organismo"].isin(f_orgtype)
if f_entity and "Entidad" in df.columns:
    mask &= df["Entidad"].isin(f_entity)
if f_media_type and "Tipo de medio" in df.columns:
    mask &= df["Tipo de medio"].isin(f_media_type)
if f_media_name and "Medio de comunicación" in df.columns:
    mask &= df["Medio de comunicación"].isin(f_media_name)

mask &= df["Importe sin IVA"].between(rango[0], rango[1])
df_filtered = df.loc[mask]

st.info(
    f"{tr('showing')}: "
    f"{tr('years')}({', '.join(map(str, f_years)) if f_years else tr('all')}), "
    f"{tr('org_type')}({len(f_orgtype) if f_orgtype else tr('all')}), "
    f"{tr('entity')}({len(f_entity) if f_entity else tr('all')}), "
    f"{tr('media_type')}({len(f_media_type) if f_media_type else tr('all')}), "
    f"{tr('media_name')}({len(f_media_name) if f_media_name else tr('all')})"
)

# ==================================
# KPIs
# ==================================
m1, m2, m3, m4, m5 = st.columns(5)

total_inv = float(df_filtered["Importe sin IVA"].sum()) if len(df_filtered) else 0.0
avg_inv = float(df_filtered["Importe sin IVA"].mean()) if len(df_filtered) else 0.0
n_medios = int(df_filtered["Medio de comunicación"].nunique()) if ("Medio de comunicación" in df_filtered.columns and len(df_filtered)) else 0
n_reg = int(len(df_filtered))

if len(df_filtered) and total_inv > 0 and "Medio de comunicación" in df_filtered.columns:
    top1 = float(df_filtered.groupby("Medio de comunicación")["Importe sin IVA"].sum().max())
    pct_top1 = 100.0 * top1 / total_inv
else:
    pct_top1 = 0.0

m1.metric(tr("kpi_total"), fmt_eur(total_inv, 2))
m2.metric(tr("kpi_avg"), fmt_eur(avg_inv, 2))
m3.metric(tr("kpi_n_media"), f"{n_medios}")
m4.metric(tr("kpi_rows"), f"{n_reg}")
m5.metric(tr("kpi_top_conc"), f"{pct_top1:.1f}%")

st.markdown("---")

# ==================================
# Gráficos
# ==================================
col1, col2 = st.columns(2)

with col1:
    st.subheader(tr("chart_by_media_type"))
    if len(df_filtered) and "Tipo de medio" in df_filtered.columns:
        media_type_data = (
            df_filtered.groupby("Tipo de medio")["Importe sin IVA"]
            .sum()
            .sort_values(ascending=True)
            .reset_index()
        )
        fig_media_type = px.bar(
            media_type_data,
            x="Importe sin IVA",
            y="Tipo de medio",
            orientation="h",
            color_discrete_sequence=[PASTEL[0]],
            text_auto=True
        )
        apply_minimal_layout(fig_media_type)
        fig_media_type.update_traces(texttemplate='%{x:,.0f} €', textposition='outside')
        st.plotly_chart(fig_media_type, use_container_width=True)
    else:
        st.caption(tr("no_data"))

with col2:
    st.subheader(tr("chart_top_media"))
    if len(df_filtered) and "Medio de comunicación" in df_filtered.columns:
        top_10 = (
            df_filtered.groupby("Medio de comunicación")["Importe sin IVA"]
            .sum()
            .nlargest(10)
            .sort_values(ascending=True)
            .reset_index()
        )
        fig_bar_medios = px.bar(
            top_10,
            x="Importe sin IVA",
            y="Medio de comunicación",
            orientation="h",
            color_discrete_sequence=[PASTEL[1]],
            text_auto=True
        )
        apply_minimal_layout(fig_bar_medios)
        fig_bar_medios.update_traces(texttemplate='%{x:,.0f} €', textposition='outside')
        st.plotly_chart(fig_bar_medios, use_container_width=True)
    else:
        st.caption(tr("no_data"))

col3, col4 = st.columns(2)

with col3:
    st.subheader(tr("chart_by_entity"))
    if len(df_filtered) and "Entidad" in df_filtered.columns:
        ent_data = (
            df_filtered.groupby("Entidad")["Importe sin IVA"]
            .sum()
            .reset_index()
            .sort_values("Importe sin IVA", ascending=True)
            .tail(15)
        )
        fig_ent = px.bar(
            ent_data,
            x="Importe sin IVA",
            y="Entidad",
            orientation="h",
            color_discrete_sequence=[PASTEL[2]],
            text_auto=True
        )
        apply_minimal_layout(fig_ent)
        fig_ent.update_traces(texttemplate='%{x:,.0f} €', textposition='outside')
        st.plotly_chart(fig_ent, use_container_width=True)
    else:
        st.caption(tr("no_data"))

with col4:
    st.subheader(tr("chart_evolution"))
    if len(df_filtered) and "Año" in df_filtered.columns:
        evol = df_filtered.groupby(["Año"])["Importe sin IVA"].sum().reset_index()
        evol["Importe Real"] = evol.apply(lambda r: r["Importe sin IVA"] * IPC_FACTORS.get(str(r["Año"]), 1.0), axis=1)
        
        evol_melt = evol.melt(id_vars="Año", value_vars=["Importe sin IVA", "Importe Real"], 
                             var_name="Tipo", value_name="Importe")
        evol_melt["Tipo"] = evol_melt["Tipo"].map({"Importe sin IVA": tr("nominal"), "Importe Real": tr("real")})

        fig_line = px.line(evol_melt, x="Año", y="Importe", color="Tipo", markers=True, 
                          color_discrete_sequence=[PASTEL[3], PASTEL[4]])
        apply_minimal_layout(fig_line)
        fig_line.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        fig_line.update_yaxes(range=[0, evol["Importe Real"].max() * 1.1])
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.caption(tr("no_data"))

st.markdown("---")

# ==================================
# Descargas
# ==================================
st.subheader(tr("downloads"))

c_dl1, c_dl2, c_dl3 = st.columns(3)

with c_dl1:
    st.download_button(
        tr("dl_filtered"),
        df_to_csv_bytes(df_filtered),
        file_name="publicidad_filtrada.csv",
        mime="text/csv",
        use_container_width=True,
    )

with c_dl2:
    ranking_medios = (
        df_filtered.groupby("Medio de comunicación")["Importe sin IVA"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        if (len(df_filtered) and "Medio de comunicación" in df_filtered.columns)
        else pd.DataFrame(columns=["Medio de comunicación", "Importe sin IVA"])
    )
    st.download_button(
        tr("dl_ranking_media"),
        df_to_csv_bytes(ranking_medios),
        file_name="ranking_medios.csv",
        mime="text/csv",
        use_container_width=True,
    )

with c_dl3:
    ranking_ent = (
        df_filtered.groupby("Entidad")["Importe sin IVA"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        if (len(df_filtered) and "Entidad" in df_filtered.columns)
        else pd.DataFrame(columns=["Entidad", "Importe sin IVA"])
    )
    st.download_button(
        tr("dl_ranking_entity"),
        df_to_csv_bytes(ranking_ent),
        file_name="ranking_entidades.csv",
        mime="text/csv",
        use_container_width=True,
    )

# ==================================
# Tabla
# ==================================
st.subheader(tr("table_title"))

preferred_cols = [c for c in PREFERRED if c in df_filtered.columns]
rest_cols = [c for c in df_filtered.columns if c not in preferred_cols]
cols_show = preferred_cols + rest_cols

df_view = df_filtered[cols_show].copy()
if "Importe sin IVA" in df_view.columns:
    df_view["Importe sin IVA"] = df_view["Importe sin IVA"].map(lambda x: fmt_eur(x, 2))

st.data_editor(
    df_view,
    use_container_width=True,
    hide_index=True,
    disabled=True,
    column_config={
        "Importe sin IVA": st.column_config.TextColumn("Importe", help="Importe en euros (formateado)")
    } if "Importe sin IVA" in df_view.columns else None
)

st.caption(tr("table_note"))
