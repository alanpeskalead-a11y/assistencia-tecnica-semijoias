"""Perguntas de negócio. Cada função devolve um DataFrame pronto para
relatório/visualização. ``responder_tudo`` agrega tudo + KPIs.

Glossário do negócio (distribuidora de semijoias):
- "Assistência de cliente": peça que o lojista devolve para conserto/garantia.
- "Assistência de fornecedor": peça que a empresa envia à oficina para consertar.
- "Retorno": peça consertada que volta da oficina.
- Operação "Em Garantia" x "Pré Cadastro"/pago define quem arca com o custo.
"""
from __future__ import annotations

import pandas as pd


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _existe(df: pd.DataFrame | None, *cols: str) -> bool:
    return df is not None and all(c in df.columns for c in cols)


def _top(serie: pd.Series, n: int, nome_valor: str) -> pd.DataFrame:
    out = serie.head(n).rename(nome_valor).reset_index()
    return out


# --------------------------------------------------------------------------- #
# P1 — Volume e valor ao longo do tempo (sazonalidade)
# --------------------------------------------------------------------------- #
def serie_temporal_cliente(b: dict) -> pd.DataFrame:
    df = b.get("cliente_itens")
    if not _existe(df, "competencia"):
        return pd.DataFrame()
    g = (df.groupby("competencia")
           .agg(assistencias=("cod_assistencia", "nunique"),
                itens=("cod_assistencia", "size"),
                valor=("valor_total", "sum"))
           .reset_index()
           .sort_values("competencia"))
    return g


def serie_temporal_fornecedor(b: dict) -> pd.DataFrame:
    df = b.get("fornecedor_os")
    if not _existe(df, "competencia"):
        return pd.DataFrame()
    g = (df.groupby("competencia")
           .agg(os_enviadas=("numero", "nunique"),
                valor_enviado=("valor_total", "sum"))
           .reset_index()
           .sort_values("competencia"))
    return g


# --------------------------------------------------------------------------- #
# P2 — Principais motivos de entrada (qualidade)
# --------------------------------------------------------------------------- #
def motivos(b: dict, n: int = 12) -> pd.DataFrame:
    frames = []
    for chave, origem in [("cliente_os", "cliente"), ("fornecedor_os", "fornecedor")]:
        df = b.get(chave)
        if _existe(df, "motivo_padrao"):
            vc = df["motivo_padrao"].value_counts().head(n)
            frames.append(_top(vc, n, "qtd").assign(origem=origem)
                          .rename(columns={"index": "motivo", "motivo_padrao": "motivo"}))
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True)
    if "motivo" not in out.columns and out.columns[0] != "motivo":
        out = out.rename(columns={out.columns[0]: "motivo"})
    return out


# --------------------------------------------------------------------------- #
# P3 — Serviços mais executados e seu custo
# --------------------------------------------------------------------------- #
def servicos_cliente(b: dict, n: int = 15) -> pd.DataFrame:
    df = b.get("cliente_itens")
    if not _existe(df, "descr_servico"):
        return pd.DataFrame()
    return _top(df["descr_servico"].value_counts().head(n), n, "qtd") \
        .rename(columns={"index": "servico", "descr_servico": "servico"})


def servicos_fornecedor_custo(b: dict, n: int = 15) -> pd.DataFrame:
    df = b.get("fornecedor_servicos")
    if not _existe(df, "descr_servico", "valor_total"):
        return pd.DataFrame()
    g = (df.groupby("descr_servico")
           .agg(qtd=("descr_servico", "size"),
                valor_total=("valor_total", "sum"),
                valor_medio_un=("valor_unitario", "mean"))
           .sort_values("valor_total", ascending=False)
           .head(n).reset_index()
           .rename(columns={"descr_servico": "servico"}))
    return g


# --------------------------------------------------------------------------- #
# P4 — Clientes (lojistas) que mais geram assistência
# --------------------------------------------------------------------------- #
def top_clientes(b: dict, n: int = 15) -> pd.DataFrame:
    df = b.get("cliente_itens")
    if not _existe(df, "nome_cliente"):
        return pd.DataFrame()
    g = (df.groupby("nome_cliente")
           .agg(assistencias=("cod_assistencia", "nunique"),
                itens=("cod_assistencia", "size"),
                valor=("valor_total", "sum"))
           .sort_values("assistencias", ascending=False)
           .head(n).reset_index())
    return g


# --------------------------------------------------------------------------- #
# P5 — Oficinas/fornecedores: volume, custo, prazo
# --------------------------------------------------------------------------- #
def top_fornecedores(b: dict, n: int = 15) -> pd.DataFrame:
    df = b.get("fornecedor_os")
    if not _existe(df, "nome_fornecedor"):
        return pd.DataFrame()
    aggs = {"os": ("numero", "nunique"), "valor_total": ("valor_total", "sum")}
    if "lead_time_retorno_dias" in df.columns:
        aggs["lead_time_medio"] = ("lead_time_retorno_dias", "mean")
    if "dentro_do_prazo" in df.columns:
        aggs["pct_no_prazo"] = ("dentro_do_prazo", "mean")
    g = (df.groupby("nome_fornecedor").agg(**aggs)
           .sort_values("os", ascending=False).head(n).reset_index())
    if "pct_no_prazo" in g.columns:
        g["pct_no_prazo"] = (g["pct_no_prazo"] * 100).round(1)
    if "lead_time_medio" in g.columns:
        g["lead_time_medio"] = g["lead_time_medio"].round(1)
    return g


# --------------------------------------------------------------------------- #
# P6 — Lead time e SLA
# --------------------------------------------------------------------------- #
def lead_time_resumo(b: dict) -> pd.DataFrame:
    linhas = []
    dfc = b.get("cliente_itens")
    if _existe(dfc, "lead_time_dias"):
        s = dfc["lead_time_dias"].dropna()
        if len(s):
            linhas.append(dict(fluxo="Cliente (chegada→devolução)", n=len(s),
                               media=round(s.mean(), 1), mediana=s.median(),
                               p90=round(s.quantile(0.9), 1)))
    dff = b.get("fornecedor_os")
    if _existe(dff, "lead_time_retorno_dias"):
        s = dff["lead_time_retorno_dias"].dropna()
        if len(s):
            linhas.append(dict(fluxo="Fornecedor (envio→retorno)", n=len(s),
                               media=round(s.mean(), 1), mediana=s.median(),
                               p90=round(s.quantile(0.9), 1)))
    return pd.DataFrame(linhas)


# --------------------------------------------------------------------------- #
# P7 — Garantia vs pago
# --------------------------------------------------------------------------- #
def garantia_vs_pago(b: dict) -> pd.DataFrame:
    df = b.get("cliente_os")
    if not _existe(df, "operacao_padrao"):
        return pd.DataFrame()
    g = (df.groupby("operacao_padrao")
           .agg(os=("numero", "nunique"), valor=("valor_total", "sum"))
           .sort_values("os", ascending=False).reset_index()
           .rename(columns={"operacao_padrao": "operacao"}))
    return g


# --------------------------------------------------------------------------- #
# P8 — Produtos com mais defeito
# --------------------------------------------------------------------------- #
def produtos_com_mais_defeito(b: dict, n: int = 15) -> pd.DataFrame:
    df = b.get("cliente_itens")
    if not _existe(df, "descr_produto"):
        return pd.DataFrame()
    return _top(df["descr_produto"].value_counts().head(n), n, "ocorrencias") \
        .rename(columns={"index": "produto", "descr_produto": "produto"})


# --------------------------------------------------------------------------- #
# P9 — Custo (oficinas) vs receita (clientes)
# --------------------------------------------------------------------------- #
def custo_vs_receita(b: dict) -> dict:
    res = {}
    dfc = b.get("cliente_itens")
    if _existe(dfc, "valor_total"):
        res["receita_servicos_cliente"] = float(dfc["valor_total"].sum())
    dff = b.get("fornecedor_os")
    if _existe(dff, "valor_total"):
        res["custo_oficinas"] = float(dff["valor_total"].sum())
    if "receita_servicos_cliente" in res and "custo_oficinas" in res:
        res["resultado"] = res["receita_servicos_cliente"] - res["custo_oficinas"]
    return res


# --------------------------------------------------------------------------- #
# P10 — Status / funil
# --------------------------------------------------------------------------- #
def status_funil(b: dict) -> pd.DataFrame:
    df = b.get("cliente_os")
    if not _existe(df, "status_assist_forne"):
        return pd.DataFrame()
    return df["status_assist_forne"].value_counts().rename("qtd").reset_index() \
        .rename(columns={"index": "status", "status_assist_forne": "status"})


# --------------------------------------------------------------------------- #
# KPIs gerais
# --------------------------------------------------------------------------- #
def kpis(b: dict) -> dict:
    k = {}
    dfc = b.get("cliente_itens")
    if dfc is not None:
        if "cod_assistencia" in dfc.columns:
            k["assistencias_cliente"] = int(dfc["cod_assistencia"].nunique())
        k["itens_servico_cliente"] = int(len(dfc))
        if "nome_cliente" in dfc.columns:
            k["clientes_distintos"] = int(dfc["nome_cliente"].nunique())
        if ("data_emissao" in dfc.columns
                and pd.api.types.is_datetime64_any_dtype(dfc["data_emissao"])
                and dfc["data_emissao"].notna().any()):
            k["periodo_cliente"] = (
                f"{dfc['data_emissao'].min():%d/%m/%Y} a "
                f"{dfc['data_emissao'].max():%d/%m/%Y}")
        if "lead_time_dias" in dfc.columns:
            k["lead_time_medio_cliente"] = round(dfc["lead_time_dias"].mean(), 1)
    dff = b.get("fornecedor_os")
    if dff is not None and "numero" in dff.columns:
        k["os_fornecedor"] = int(dff["numero"].nunique())
        if "nome_fornecedor" in dff.columns:
            k["oficinas_distintas"] = int(dff["nome_fornecedor"].nunique())
    k.update(custo_vs_receita(b))
    return k


def responder_tudo(b: dict) -> dict:
    """Executa todas as análises e devolve um dicionário de resultados."""
    return {
        "kpis": kpis(b),
        "serie_cliente": serie_temporal_cliente(b),
        "serie_fornecedor": serie_temporal_fornecedor(b),
        "motivos": motivos(b),
        "servicos_cliente": servicos_cliente(b),
        "servicos_fornecedor_custo": servicos_fornecedor_custo(b),
        "top_clientes": top_clientes(b),
        "top_fornecedores": top_fornecedores(b),
        "lead_time": lead_time_resumo(b),
        "garantia_vs_pago": garantia_vs_pago(b),
        "produtos_defeito": produtos_com_mais_defeito(b),
        "custo_vs_receita": custo_vs_receita(b),
        "status_funil": status_funil(b),
    }
