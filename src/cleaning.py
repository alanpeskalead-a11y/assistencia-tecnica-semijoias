"""Conversão de tipos: números no padrão BR e datas dd/mm/aaaa."""
from __future__ import annotations

import pandas as pd

# Substrings que identificam colunas numéricas (valores e quantidades)
PADROES_NUMERICOS = (
    "valor", "total", "qtd", "quantidade", "peso",
    "acrescimo", "desconto", "merc", "parcelas",
)
# Substrings que identificam colunas de data
PADROES_DATA = (
    "emissao", "data", "prev", "devol", "retorno", "envio",
    "chegada", "cancelada", "encerramento", "residuada", "fat",
)
# Colunas que parecem número mas são CÓDIGOS (mantém como texto)
EXCECOES_TEXTO = (
    "numero", "codigo", "cod", "item", "sequencia", "seq",
    "n_fornecedor", "n_cliente", "n_vendedor", "n_atendente",
    "produto", "prod_fornec", "lote", "nota", "serie", "tes",
)


def to_number(series: pd.Series) -> pd.Series:
    """'1.234,56' -> 1234.56 ; '63,0' -> 63.0 ; '' -> NaN."""
    s = series.astype("string").str.strip()
    s = s.replace({"": pd.NA, "-": pd.NA})
    s = s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")


def to_date(series: pd.Series) -> pd.Series:
    """Converte datas dd/mm/aaaa (com ou sem hora) para datetime."""
    s = series.astype("string").str.strip().replace({"": pd.NA})
    return pd.to_datetime(s, dayfirst=True, errors="coerce")


def _eh_numerica(col: str) -> bool:
    if any(col == e or col.startswith(e + "_") for e in EXCECOES_TEXTO):
        return False
    return any(p in col for p in PADROES_NUMERICOS)


def _eh_data(col: str) -> bool:
    return any(p in col for p in PADROES_DATA)


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica conversões de tipo por heurística de nome de coluna."""
    df = df.copy()
    for col in df.columns:
        if _eh_data(col):
            convertida = to_date(df[col])
            # só adota se converteu uma fração razoável (evita falso positivo)
            if convertida.notna().mean() >= 0.30:
                df[col] = convertida
                continue
        if _eh_numerica(col):
            df[col] = to_number(df[col])
    # normaliza colunas de texto-chave (códigos) removendo espaços
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype("string").str.strip()
    return df


def limpar_todas(bases: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {nome: limpar(df) for nome, df in bases.items()}
