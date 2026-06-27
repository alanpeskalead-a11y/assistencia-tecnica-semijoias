"""Leitura dos CSVs brutos e normalização de nomes de colunas."""
from __future__ import annotations

import re
import unicodedata

import pandas as pd

from . import config


def normalizar_coluna(nome: str) -> str:
    """Converte 'Descr. Serviço' -> 'descr_servico' (snake_case sem acento)."""
    nome = nome.strip()
    nome = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode("ascii")
    nome = nome.lower()
    nome = re.sub(r"[^\w]+", "_", nome)      # tudo que não é letra/dígito vira _
    nome = re.sub(r"_+", "_", nome).strip("_")
    return nome


def _ler_com_encoding(path) -> pd.DataFrame:
    """Tenta ler o CSV testando uma lista de encodings."""
    ultimo_erro = None
    for enc in config.ENCODINGS_FALLBACK:
        try:
            opts = dict(config.CSV_READ_OPTS)
            opts["encoding"] = enc
            return pd.read_csv(path, **opts)
        except (UnicodeDecodeError, UnicodeError) as e:
            ultimo_erro = e
            continue
    raise ultimo_erro if ultimo_erro else RuntimeError(f"Falha ao ler {path}")


def carregar_bruto(logical_name: str) -> pd.DataFrame:
    """Carrega um arquivo bruto pelo nome lógico e normaliza as colunas."""
    path = config.raw_path(logical_name)
    df = _ler_com_encoding(path)
    df.columns = [normalizar_coluna(c) for c in df.columns]
    # Remove colunas totalmente vazias (comuns nesses exports de ERP)
    df = df.dropna(axis=1, how="all")
    # Remove linhas totalmente vazias
    df = df.dropna(axis=0, how="all").reset_index(drop=True)
    df.attrs["fonte"] = path.name
    return df


def carregar_todas() -> dict[str, pd.DataFrame]:
    """Carrega todas as bases lógicas definidas em config.FILES."""
    bases: dict[str, pd.DataFrame] = {}
    for nome in config.FILES:
        try:
            bases[nome] = carregar_bruto(nome)
        except FileNotFoundError:
            print(f"[aviso] arquivo não encontrado para '{nome}' — pulando.")
    return bases


if __name__ == "__main__":
    for nome, df in carregar_todas().items():
        print(f"\n=== {nome}  ({df.attrs.get('fonte')}) ===")
        print(f"linhas: {len(df):>6} | colunas: {len(df.columns)}")
        print("colunas:", list(df.columns))
