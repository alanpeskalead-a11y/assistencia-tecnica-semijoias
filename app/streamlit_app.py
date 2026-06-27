"""Painel interativo de Assistência Técnica (fase 2).

Rodar (na raiz do projeto):
    streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from src import datasets, analysis

st.set_page_config(page_title="Assistência Técnica — Semijoias",
                   page_icon="💍", layout="wide")


@st.cache_data(show_spinner="Carregando dados...")
def carregar():
    bases = datasets.carregar_e_construir()
    return bases, analysis.responder_tudo(bases)


st.title("💍 Assistência Técnica — Conserto de Joias e Semijoias")
st.caption("Painel interativo de insights operacionais")

try:
    bases, res = carregar()
except Exception as e:  # noqa: BLE001
    st.error(f"Não foi possível carregar os dados: {e}")
    st.stop()

k = res["kpis"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Assistências (cliente)", k.get("assistencias_cliente", "—"))
c2.metric("Clientes distintos", k.get("clientes_distintos", "—"))
c3.metric("OS a oficinas", k.get("os_fornecedor", "—"))
c4.metric("Lead time médio (d)", k.get("lead_time_medio_cliente", "—"))

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Volume", "🔧 Serviços & Motivos", "🏪 Clientes & Oficinas", "⏱️ Prazos"])

with tab1:
    s = res["serie_cliente"]
    if not s.empty:
        st.subheader("Volume mensal de assistências (cliente)")
        st.line_chart(s.set_index("competencia")[["assistencias", "itens"]])
    sf = res["serie_fornecedor"]
    if not sf.empty:
        st.subheader("OS enviadas às oficinas")
        st.bar_chart(sf.set_index("competencia")["os_enviadas"])

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Serviços mais executados")
        st.dataframe(res["servicos_cliente"], use_container_width=True, hide_index=True)
        st.subheader("Motivos de entrada")
        st.dataframe(res["motivos"], use_container_width=True, hide_index=True)
    with col2:
        st.subheader("Custo por serviço (oficinas)")
        st.dataframe(res["servicos_fornecedor_custo"], use_container_width=True, hide_index=True)
        st.subheader("Produtos com mais ocorrências")
        st.dataframe(res["produtos_defeito"], use_container_width=True, hide_index=True)

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top clientes")
        st.dataframe(res["top_clientes"], use_container_width=True, hide_index=True)
    with col2:
        st.subheader("Top oficinas")
        st.dataframe(res["top_fornecedores"], use_container_width=True, hide_index=True)
    st.subheader("Garantia x Pago")
    st.dataframe(res["garantia_vs_pago"], use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Lead time e SLA")
    st.dataframe(res["lead_time"], use_container_width=True, hide_index=True)
    cvr = res["custo_vs_receita"]
    if cvr:
        st.subheader("Custo (oficinas) vs Receita (cliente)")
        st.json(cvr)
