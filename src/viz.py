"""Gráficos da análise (matplotlib/seaborn) salvos em reports/figures."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # backend sem display (gera arquivos)
import matplotlib.pyplot as plt
import seaborn as sns

from . import config

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.bbox"] = "tight"

FIG = config.FIGURES_DIR


def _salvar(fig, nome: str) -> Path:
    caminho = FIG / nome
    fig.savefig(caminho)
    plt.close(fig)
    return caminho


def serie_temporal(df, col_x, cols_y, titulo, nome) -> Path | None:
    if df is None or df.empty:
        return None
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for c in cols_y:
        if c in df.columns:
            ax.plot(df[col_x].astype(str), df[c], marker="o", label=c)
    ax.set_title(titulo)
    ax.set_xlabel("Competência")
    ax.legend()
    plt.xticks(rotation=45, ha="right")
    return _salvar(fig, nome)


def barras(df, col_cat, col_val, titulo, nome, horizontal=True) -> Path | None:
    if df is None or df.empty:
        return None
    d = df.sort_values(col_val, ascending=horizontal).tail(15)
    fig, ax = plt.subplots(figsize=(9, max(4, 0.45 * len(d))))
    if horizontal:
        ax.barh(d[col_cat].astype(str), d[col_val], color=sns.color_palette()[0])
    else:
        ax.bar(d[col_cat].astype(str), d[col_val], color=sns.color_palette()[0])
        plt.xticks(rotation=45, ha="right")
    ax.set_title(titulo)
    return _salvar(fig, nome)


def pizza(df, col_cat, col_val, titulo, nome) -> Path | None:
    if df is None or df.empty:
        return None
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(df[col_val], labels=df[col_cat].astype(str), autopct="%1.1f%%",
           startangle=90, counterclock=False)
    ax.set_title(titulo)
    return _salvar(fig, nome)


def gerar_todos(res: dict) -> dict[str, Path]:
    """Gera o conjunto de figuras a partir do dict de resultados da análise."""
    figs: dict[str, Path] = {}

    def reg(nome, p):
        if p is not None:
            figs[nome] = p

    reg("serie_cliente", serie_temporal(
        res.get("serie_cliente"), "competencia", ["assistencias", "itens"],
        "Volume de assistências de cliente por mês", "01_serie_cliente.png"))
    reg("serie_fornecedor", serie_temporal(
        res.get("serie_fornecedor"), "competencia", ["os_enviadas"],
        "OS enviadas a oficinas por mês", "02_serie_fornecedor.png"))
    reg("servicos_cliente", barras(
        res.get("servicos_cliente"), "servico", "qtd",
        "Serviços mais executados (cliente)", "03_servicos_cliente.png"))
    reg("servicos_custo", barras(
        res.get("servicos_fornecedor_custo"), "servico", "valor_total",
        "Custo total por serviço (oficinas)", "04_servicos_custo.png"))
    reg("top_clientes", barras(
        res.get("top_clientes"), "nome_cliente", "assistencias",
        "Clientes com mais assistências", "05_top_clientes.png"))
    reg("top_fornecedores", barras(
        res.get("top_fornecedores"), "nome_fornecedor", "os",
        "Oficinas com mais OS", "06_top_fornecedores.png"))
    reg("produtos_defeito", barras(
        res.get("produtos_defeito"), "produto", "ocorrencias",
        "Produtos com mais ocorrências de assistência", "07_produtos_defeito.png"))
    reg("garantia", pizza(
        res.get("garantia_vs_pago"), "operacao", "os",
        "Garantia x Pago (nº de OS)", "08_garantia.png"))
    return figs
