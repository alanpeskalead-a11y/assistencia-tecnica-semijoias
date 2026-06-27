"""Pipeline completo: carrega -> limpa -> analisa -> gráficos -> relatório.

Uso (na raiz do projeto):
    python scripts/run_pipeline.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# garante que a raiz do projeto está no sys.path para importar 'src'
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from src import config, datasets, analysis, viz
from scripts.gerar_relatorio import montar_relatorio


def salvar_processados(bases: dict[str, pd.DataFrame], res: dict) -> None:
    """Salva as tabelas limpas e os rankings em data/processed (CSV)."""
    for nome, df in bases.items():
        df.to_csv(config.PROCESSED_DIR / f"{nome}.csv", index=False, encoding="utf-8-sig")
    for nome, obj in res.items():
        if isinstance(obj, pd.DataFrame) and not obj.empty:
            obj.to_csv(config.PROCESSED_DIR / f"analise_{nome}.csv",
                       index=False, encoding="utf-8-sig")


def main() -> None:
    print(">> 1/5 Carregando e limpando dados...")
    bases = datasets.carregar_e_construir()
    for nome, df in bases.items():
        print(f"   - {nome:22} {len(df):>6} linhas, {len(df.columns)} colunas")

    print(">> 2/5 Rodando análises...")
    res = analysis.responder_tudo(bases)

    print(">> 3/5 Gerando gráficos...")
    figs = viz.gerar_todos(res)
    print(f"   - {len(figs)} figuras em {config.FIGURES_DIR}")

    print(">> 4/5 Salvando dados processados...")
    salvar_processados(bases, res)

    print(">> 5/5 Montando relatório Word...")
    destino = config.REPORTS_DIR / "relatorio_assistencia_tecnica.docx"
    montar_relatorio(res, figs, destino)
    print(f"\nConcluído! Relatório: {destino}")

    # KPIs no console
    print("\n--- KPIs ---")
    for k, v in res["kpis"].items():
        print(f"   {k}: {v}")


if __name__ == "__main__":
    main()
