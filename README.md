# Análise de Assistência Técnica — Conserto de Joias e Semijoias

Projeto de análise de dados sobre o fluxo de **assistência técnica** de uma
distribuidora de semijoias: peças que os lojistas devolvem para conserto/garantia,
o envio dessas peças para **oficinas/fornecedores** e o **retorno** das peças
consertadas. O objetivo é responder perguntas de negócio (qualidade, custo,
prazo, recorrência) e gerar um relatório executivo.

## 🎯 Perguntas de negócio respondidas

1. Qual o **volume e a sazonalidade** das assistências ao longo do tempo?
2. Quais os principais **motivos** de entrada (sinais de qualidade)?
3. Quais **serviços** são mais executados e quanto custam nas oficinas?
4. Quais **clientes (lojistas)** mais geram assistência?
5. Quais **oficinas** recebem mais volume, custam mais e cumprem prazo?
6. Qual o **lead time** de conserto e o cumprimento de **SLA**?
7. Qual o mix **Garantia x Pago** e o custo absorvido?
8. Quais **produtos** apresentam mais ocorrências de defeito?
9. **Custo** (oficinas) vs **receita** (serviços ao cliente).
10. **Status / funil** das ordens de assistência.

## 🗂️ Estrutura

```
.
├── data/
│   ├── raw/            # CSVs brutos (NÃO versionados — contêm dados de clientes)
│   └── processed/      # tabelas limpas e rankings gerados
├── src/                # código-fonte da análise
│   ├── config.py       # caminhos e mapeamento dos arquivos
│   ├── data_io.py      # leitura + normalização de colunas
│   ├── cleaning.py     # conversão de tipos (números BR, datas)
│   ├── datasets.py     # tabelas analíticas + engenharia de atributos
│   ├── analysis.py     # perguntas de negócio
│   └── viz.py          # gráficos
├── scripts/
│   ├── run_pipeline.py     # pipeline completo (ponto de entrada)
│   └── gerar_relatorio.py  # monta o relatório .docx
├── app/
│   └── streamlit_app.py    # painel interativo (fase 2)
├── reports/            # relatório .docx e figuras geradas
├── notebooks/          # exploração
├── requirements.txt
└── README.md
```

## 🚀 Como rodar

```bash
# 1. criar ambiente virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# (Linux/Mac: source .venv/bin/activate)

# 2. instalar dependências
pip install -r requirements.txt

# 3. rodar o pipeline completo (gera processados, figuras e relatório)
python scripts/run_pipeline.py

# 4. (fase 2) abrir o painel interativo
streamlit run app/streamlit_app.py
```

O relatório sai em `reports/relatorio_assistencia_tecnica.docx` e as figuras em
`reports/figures/`.

## 📦 Dados

Os CSVs originais ficam na raiz do projeto (ou em `data/raw/`). Usamos apenas as
**bases limpas**; os arquivos `relacao_*` são relatórios formatados (encoding
quebrado) e ficam de fora. As principais tabelas:

| Lógico | Arquivo | Conteúdo |
|---|---|---|
| `cliente_os` | `assistencias_tecnicas_cliente.csv` | OS de assistência do cliente |
| `cliente_itens` | `base_item_assistencia.csv` | Item/serviço por assistência (base histórica) |
| `fornecedor_os` | `assistencias_tecnicas_fornecedor.csv` | OS enviadas às oficinas |
| `fornecedor_itens` | `itens_assistencia_tecnica_fornecedor.csv` | Itens enviados |
| `fornecedor_servicos` | `servico_assistencia_tecnica_fornecedor.csv` | Serviços e custos |
| `retorno_os` | `retornos_assistencia_fornecedor.csv` | Retornos das oficinas |
| `retorno_itens` | `itens_retornado_assistencia_fornecedor.csv` | Itens retornados |

> ⚠️ **Privacidade:** as bases contêm nomes de clientes e fornecedores. O
> `.gitignore` já bloqueia os CSVs — **não** suba dados reais para o GitHub.

## 🔭 Roadmap

- [x] Carga, limpeza e modelo de dados
- [x] Análises e perguntas de negócio
- [x] Relatório executivo (.docx) + gráficos
- [x] Esqueleto do painel Streamlit
- [ ] Validação dos números e refino dos insights
- [ ] Publicação do painel (Streamlit Community Cloud)
