"""Monta o relatório executivo (.docx) com KPIs, tabelas e gráficos."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


AZUL = RGBColor(0x1F, 0x3A, 0x5F)


def _fmt_moeda(v) -> str:
    try:
        return ("R$ " + f"{float(v):,.2f}").replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "-"


def _tabela(doc: Document, df: pd.DataFrame, max_linhas: int = 15) -> None:
    if df is None or df.empty:
        doc.add_paragraph("(sem dados disponíveis para este recorte)")
        return
    df = df.head(max_linhas)
    tab = doc.add_table(rows=1, cols=len(df.columns))
    try:
        tab.style = "Light Grid Accent 1"
    except KeyError:
        tab.style = "Table Grid"
    for j, col in enumerate(df.columns):
        cel = tab.rows[0].cells[j]
        cel.text = str(col)
        for p in cel.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(9)
    for _, linha in df.iterrows():
        cells = tab.add_row().cells
        for j, val in enumerate(linha):
            if isinstance(val, float):
                val = f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            cells[j].text = "" if pd.isna(val) else str(val)
            for p in cells[j].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)


def _h(doc, texto, nivel=1):
    h = doc.add_heading(texto, level=nivel)
    for r in h.runs:
        r.font.color.rgb = AZUL
    return h


def _fig(doc, figs, chave):
    p = figs.get(chave)
    if p and Path(p).exists():
        doc.add_picture(str(p), width=Inches(6.0))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def montar_relatorio(res: dict, figs: dict, destino: Path) -> Path:
    doc = Document()

    # ---- Capa ----
    t = doc.add_heading("Análise de Assistência Técnica", level=0)
    for r in t.runs:
        r.font.color.rgb = AZUL
    sub = doc.add_paragraph("Conserto de Joias e Semijoias — Relatório de Insights")
    sub.runs[0].font.size = Pt(13)
    sub.runs[0].font.italic = True
    doc.add_paragraph(f"Gerado em {datetime.now():%d/%m/%Y %H:%M}")
    doc.add_paragraph()

    # ---- Sumário executivo / KPIs ----
    _h(doc, "1. Sumário Executivo", 1)
    k = res.get("kpis", {})
    cvr = res.get("custo_vs_receita", {})
    bullets = []
    if "assistencias_cliente" in k:
        bullets.append(f"{k['assistencias_cliente']} assistências de cliente "
                       f"({k.get('itens_servico_cliente','?')} itens/serviços) "
                       f"de {k.get('clientes_distintos','?')} lojistas distintos.")
    if "periodo_cliente" in k:
        bullets.append(f"Período coberto (cliente): {k['periodo_cliente']}.")
    if "os_fornecedor" in k:
        bullets.append(f"{k['os_fornecedor']} OS enviadas a "
                       f"{k.get('oficinas_distintas','?')} oficinas.")
    if "lead_time_medio_cliente" in k:
        bullets.append(f"Lead time médio do cliente (chegada→devolução): "
                       f"{k['lead_time_medio_cliente']} dias.")
    if "custo_oficinas" in cvr:
        bullets.append(f"Custo total com oficinas: {_fmt_moeda(cvr['custo_oficinas'])}.")
    for bt in bullets:
        doc.add_paragraph(bt, style="List Bullet")

    # ---- Seções ----
    _h(doc, "2. Volume e Sazonalidade", 1)
    doc.add_paragraph("Evolução mensal do volume de assistências recebidas dos lojistas "
                      "e das ordens enviadas às oficinas.")
    _fig(doc, figs, "serie_cliente")
    _fig(doc, figs, "serie_fornecedor")

    _h(doc, "3. Motivos de Entrada (Qualidade)", 1)
    doc.add_paragraph("Principais motivos pelos quais as peças retornam — sinais de "
                      "qualidade de produção e banho.")
    _tabela(doc, res.get("motivos"))

    _h(doc, "4. Serviços Executados e Custo", 1)
    doc.add_paragraph("Serviços mais frequentes no fluxo de cliente e o custo "
                      "correspondente nas oficinas.")
    _fig(doc, figs, "servicos_cliente")
    _tabela(doc, res.get("servicos_fornecedor_custo"))
    _fig(doc, figs, "servicos_custo")

    _h(doc, "5. Clientes que Mais Geram Assistência", 1)
    _tabela(doc, res.get("top_clientes"))
    _fig(doc, figs, "top_clientes")

    _h(doc, "6. Oficinas: Volume, Custo e Prazo", 1)
    _tabela(doc, res.get("top_fornecedores"))
    _fig(doc, figs, "top_fornecedores")

    _h(doc, "7. Lead Time e SLA", 1)
    _tabela(doc, res.get("lead_time"))

    _h(doc, "8. Garantia x Pago", 1)
    _tabela(doc, res.get("garantia_vs_pago"))
    _fig(doc, figs, "garantia")

    _h(doc, "9. Produtos com Mais Ocorrências", 1)
    _tabela(doc, res.get("produtos_defeito"))
    _fig(doc, figs, "produtos_defeito")

    _h(doc, "10. Status / Funil", 1)
    _tabela(doc, res.get("status_funil"))

    _h(doc, "11. Próximos Passos", 1)
    for passo in [
        "Validar os motivos de defeito mais caros e atacar a causa raiz na produção.",
        "Negociar prazo/preço com oficinas de maior custo ou pior SLA.",
        "Monitorar clientes com alta recorrência de assistência (possível uso indevido "
        "de garantia ou problema de manuseio).",
        "Evoluir esta análise para um painel interativo (Streamlit) com filtros por "
        "período, cliente e oficina.",
    ]:
        doc.add_paragraph(passo, style="List Bullet")

    destino.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(destino))
    return destino
