"""Construção das tabelas analíticas e engenharia de atributos."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data_io, cleaning


def carregar_limpo() -> dict[str, pd.DataFrame]:
    """Pipeline: lê os brutos e aplica a limpeza de tipos."""
    return cleaning.limpar_todas(data_io.carregar_todas())


def _eh_dt(df: pd.DataFrame, *cols: str) -> bool:
    """True se todas as colunas existem e são datetime."""
    return all(c in df.columns and pd.api.types.is_datetime64_any_dtype(df[c])
               for c in cols)


def _periodo(df: pd.DataFrame, col_data: str) -> pd.DataFrame:
    """Adiciona ano, mês e competência (AAAA-MM) a partir de uma coluna de data."""
    df = df.copy()
    if col_data in df.columns and np.issubdtype(df[col_data].dtype, np.datetime64):
        df["ano"] = df[col_data].dt.year
        df["mes"] = df[col_data].dt.month
        df["competencia"] = df[col_data].dt.to_period("M").astype("string")
    return df


def enriquecer_cliente_itens(df: pd.DataFrame) -> pd.DataFrame:
    """Lead time e flags na base item/serviço de cliente."""
    df = _periodo(df, "data_emissao")
    if _eh_dt(df, "data_chegada", "data_devolucao"):
        df["lead_time_dias"] = (df["data_devolucao"] - df["data_chegada"]).dt.days
        # lead times negativos ou absurdos viram NaN
        df.loc[(df["lead_time_dias"] < 0) | (df["lead_time_dias"] > 1000),
               "lead_time_dias"] = np.nan
    if "valor_total" in df.columns:
        df["em_garantia"] = df["valor_total"].fillna(0).eq(0)
    return df


def enriquecer_fornecedor_os(df: pd.DataFrame) -> pd.DataFrame:
    """Lead time de retorno e cumprimento de SLA nas OS de fornecedor."""
    df = _periodo(df, "emissao")
    if _eh_dt(df, "data_envio", "data_retorno"):
        df["lead_time_retorno_dias"] = (df["data_retorno"] - df["data_envio"]).dt.days
        df.loc[(df["lead_time_retorno_dias"] < 0) | (df["lead_time_retorno_dias"] > 1000),
               "lead_time_retorno_dias"] = np.nan
    if _eh_dt(df, "prev_retorno", "data_retorno"):
        atraso = (df["data_retorno"] - df["prev_retorno"]).dt.days
        df["atraso_dias"] = atraso
        df["dentro_do_prazo"] = atraso <= 0
    if "data_retorno" in df.columns:
        df["retornado"] = df["data_retorno"].notna()
    return df


def construir(bases: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Aplica os enriquecimentos nas tabelas relevantes."""
    out = dict(bases)
    if "cliente_itens" in out:
        out["cliente_itens"] = enriquecer_cliente_itens(out["cliente_itens"])
    if "cliente_os" in out:
        out["cliente_os"] = _periodo(out["cliente_os"], "emissao")
    if "fornecedor_os" in out:
        out["fornecedor_os"] = enriquecer_fornecedor_os(out["fornecedor_os"])
    if "fornecedor_servicos" in out:
        out["fornecedor_servicos"] = _periodo(out["fornecedor_servicos"], "emissao")
    return out


def carregar_e_construir() -> dict[str, pd.DataFrame]:
    return construir(carregar_limpo())
