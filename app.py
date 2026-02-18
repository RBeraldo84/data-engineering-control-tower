import streamlit as st
from databricks.sdk import WorkspaceClient
import pandas as pd
import numpy as np
import plotly.express as px
import re

# ==================================================
# AUTENTICAÇÃO - HARD CODE PARA TESTE
# ==================================================
# Apenas para testes locais. Em produção, use OAuth via variáveis de ambiente.
# ⚠️ Removemos variáveis OAuth do ambiente para evitar conflito

import os

st.set_page_config(
    page_title="Neon Data Console",
    page_icon="🌌",
    layout="wide"
)

# Remove variáveis OAuth se existirem
for var in ["DATABRICKS_CLIENT_ID", "DATABRICKS_CLIENT_SECRET"]:
    if var in os.environ:
        del os.environ[var]

DATABRICKS_HOST = ""  # URL do workspace
DATABRICKS_TOKEN = ""           # PAT
DATABRICKS_WAREHOUSE_ID = ""                        # Opcional, para SQL Warehouse
DATABRICKS_WORKSPACE_ID = ""        # Apenas referência




# Cria client Databricks usando apenas PAT
from databricks.sdk import WorkspaceClient
client = WorkspaceClient(
    host=DATABRICKS_HOST,
    token=DATABRICKS_TOKEN
)

# ==================================================
# CYBERPUNK CSS
# ==================================================
st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 20% 20%, #1a0033, #000814 70%);color:#e0e0ff;}
.card {background: rgba(0,0,0,0.7);padding:20px;border-radius:18px;border:1px solid #00f5ff;box-shadow:0 0 20px #00f5ff;transition: all 0.3s ease;}
.card:hover {transform: translateY(-8px); box-shadow: 0 0 40px #ff00ff;}
.neon-green {color:#00ff9f;text-shadow:0 0 10px #00ff9f;}
.neon-red {color:#ff0055;text-shadow:0 0 10px #ff0055;}
.neon-blue {color:#00f5ff;text-shadow:0 0 10px #00f5ff;}
.section-title {font-size:22px;margin:20px 0;color:#00f5ff;}
</style>
""", unsafe_allow_html=True)

# ==================================================
# HERO
# ==================================================
st.markdown("""
<h1 class='neon-blue'>🌌 DATA ENGINEERING CYBER CONSOLE</h1>
<p>Pipeline Observability & Job Monitoring</p>
""", unsafe_allow_html=True)

# ==================================================
# FUNÇÃO ROBUSTA PARA CARREGAR JOBS
# ==================================================
@st.cache_data(ttl=60)
def load_jobs():
    jobs_data = []
    try:
        for job in client.jobs.list():
            job_name = getattr(job.settings, "name", f"Job_{job.job_id}")
            jobs_data.append({
                "job_id": job.job_id,
                "name": job_name
            })
    except Exception as e:
        st.error(f"Erro ao buscar jobs: {e}")
        return pd.DataFrame(columns=["job_id", "name"])

    if not jobs_data:
        return pd.DataFrame(columns=["job_id", "name"])

    return pd.DataFrame(jobs_data)

jobs_df = load_jobs()

# ==================================================
# FILTROS
# ==================================================
st.markdown('<div class="section-title">🔎 FILTER PIPELINES</div>', unsafe_allow_html=True)

colf1, colf2 = st.columns(2)

with colf1:
    name_filter = st.text_input("Search by name (regex supported)")

with colf2:
    if jobs_df.empty:
        st.warning("Nenhum pipeline encontrado neste workspace ou sem permissão.")
        selected_jobs = []
    else:
        selected_jobs = st.multiselect(
            "Select specific pipelines",
            options=jobs_df["name"].unique()
        )

# Aplicar filtros
filtered_df = jobs_df.copy()

if name_filter and not filtered_df.empty:
    try:
        filtered_df = filtered_df[
            filtered_df["name"].str.contains(name_filter, flags=re.IGNORECASE, regex=True)
        ]
    except:
        st.warning("Invalid regex pattern")

if selected_jobs and not filtered_df.empty:
    filtered_df = filtered_df[
        filtered_df["name"].isin(selected_jobs)
    ]

# ==================================================
# MÉTRICAS
# ==================================================
st.markdown('<div class="section-title">📊 FILTERED RESULTS</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"""
    <div class="card">
        <div>Total Pipelines (Filtered)</div>
        <h2 class="neon-green">{len(filtered_df)}</h2>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="card">
        <div>Total Pipelines (Workspace)</div>
        <h2 class="neon-blue">{len(jobs_df)}</h2>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# TABELA DE PIPELINES
# ==================================================
st.markdown('<div class="section-title">🛰️ PIPELINE LIST</div>', unsafe_allow_html=True)

# Converte job_id para string para evitar vírgulas na exibição
filtered_df["job_id"] = filtered_df["job_id"].astype(str)

st.dataframe(filtered_df, use_container_width=True)


# ==================================================
# MOCK TELEMETRY
# ==================================================
np.random.seed(42)
df = pd.DataFrame({
    "Date": pd.date_range(start="2024-01-01", periods=30),
    "Executions": np.random.randint(50, 200, 30),
})

fig = px.line(df, x="Date", y="Executions")
fig.update_traces(line_color="#00f5ff")
fig.update_layout(
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font_color="#e0e0ff"
)

st.markdown('<div class="section-title">📡 EXECUTION TELEMETRY</div>', unsafe_allow_html=True)
st.plotly_chart(fig, use_container_width=True)

