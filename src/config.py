"""Configuração central do projeto: caminhos e mapeamento dos arquivos brutos.

Os CSVs originais ficam, por padrão, na raiz do projeto (onde você os recebeu).
Se você movê-los para ``data/raw/``, o loader também os encontra lá.
"""
from __future__ import annotations

from pathlib import Path

# Raiz do projeto (pasta que contém este arquivo .../src/config.py -> sobe 1 nível)
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Procuramos os CSVs brutos primeiro em data/raw e depois na raiz do projeto
RAW_DIRS = [PROJECT_ROOT / "data" / "raw", PROJECT_ROOT]

# Saídas
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

for _d in (PROCESSED_DIR, REPORTS_DIR, FIGURES_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Mapeamento lógico -> nome do arquivo
# Usamos apenas as BASES LIMPAS. Os arquivos "relacao_*" são relatórios
# exportados (encoding quebrado) e ficam de fora da análise.
# ---------------------------------------------------------------------------
FILES = {
    # ---- Lado CLIENTE (lojistas trazem peças para conserto) ----
    # Cabeçalho das ordens de assistência recentes (mar-mai/2026)
    "cliente_os": "assistencias_tecnicas_cliente.csv",
    # Base histórica item/serviço por assistência de cliente (a mais rica)
    "cliente_itens": "base_item_assistencia.csv",

    # ---- Lado FORNECEDOR / OFICINA (envio de peças para conserto) ----
    "fornecedor_os": "assistencias_tecnicas_fornecedor.csv",
    "fornecedor_itens": "itens_assistencia_tecnica_fornecedor.csv",
    "fornecedor_servicos": "servico_assistencia_tecnica_fornecedor.csv",

    # ---- RETORNOS das oficinas ----
    "retorno_os": "retornos_assistencia_fornecedor.csv",
    "retorno_itens": "itens_retornado_assistencia_fornecedor.csv",
}

# Arquivos ignorados (relatórios formatados, encoding latin-1 quebrado)
ARQUIVOS_IGNORADOS = [
    "relacao_assistencia_tecnica_cliente.csv",
    "relacao_itens_servicos_assistencia_tecnica_cliente_2026_05_21.csv",
    "base_relacao_itens_servicos_assistencias_tecnicas_fornecedor_2026_05_21.csv",
]

# Parâmetros de leitura dos CSVs brutos (padrão ERP brasileiro)
CSV_READ_OPTS = dict(
    sep=";",
    decimal=",",
    thousands=".",
    dtype=str,          # lemos tudo como texto e convertemos no cleaning
    keep_default_na=True,
    encoding="utf-8",
    engine="python",      # mais tolerante a exports de ERP
    on_bad_lines="skip",  # ignora linhas malformadas em vez de quebrar
)
ENCODINGS_FALLBACK = ["utf-8", "utf-8-sig", "latin-1"]

# Formato de data usado nos arquivos
DATE_FORMAT = "%d/%m/%Y %H:%M:%S"
DATE_FORMAT_SHORT = "%d/%m/%Y"


def raw_path(logical_name: str) -> Path:
    """Retorna o caminho do arquivo bruto procurando em RAW_DIRS."""
    fname = FILES[logical_name]
    for d in RAW_DIRS:
        p = d / fname
        if p.exists():
            return p
    # Se não achou, devolve o caminho na raiz (erro explícito ao tentar abrir)
    return PROJECT_ROOT / fname
