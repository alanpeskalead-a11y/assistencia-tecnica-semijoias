# Documentação Técnica — Análise de Assistência Técnica de Semijoias

Este documento explica **como o projeto está organizado**, **o que cada parte
faz** e **como o dado flui** da fonte bruta até o relatório final.

---

## 1. Visão geral

O projeto analisa o fluxo de **assistência técnica** de uma distribuidora de
semijoias. Existem três elos no processo:

```
   LOJISTA (cliente)              EMPRESA                 OFICINA (fornecedor)
   devolve a peça   ───────►  registra a assistência ───────►  conserta a peça
        ◄───────────────  entrega a peça consertada  ◄───────  retorna a peça
```

A análise responde perguntas de qualidade (motivos de defeito), custo
(quanto se gasta com oficinas), prazo (lead time / SLA) e recorrência
(quais clientes e produtos mais geram assistência).

---

## 2. Estrutura de pastas

| Pasta / arquivo | Função |
|---|---|
| `data/raw/` | CSVs brutos originais (ou ficam na raiz do projeto). **Não versionado.** |
| `data/processed/` | Tabelas limpas e rankings gerados pelo pipeline. |
| `src/` | Código-fonte (a "biblioteca" do projeto). |
| `scripts/` | Pontos de entrada executáveis (pipeline e relatório). |
| `app/` | Painel interativo Streamlit (fase 2). |
| `reports/` | Relatório `.docx` e figuras `.png` geradas. |
| `notebooks/` | Exploração interativa. |
| `docs/` | Esta documentação e o dicionário de dados. |

---

## 3. Módulos do código (`src/`)

O código é dividido por responsabilidade — cada módulo faz **uma** coisa, o que
facilita manutenção e testes.

### `config.py`
Centraliza **caminhos** e o **mapeamento** "nome lógico → arquivo".
Define também os parâmetros de leitura dos CSVs (separador `;`, decimal `,`,
encoding) e lista os arquivos ignorados (`relacao_*`, que são relatórios com
encoding quebrado).

### `data_io.py`
Lê os CSVs brutos e **normaliza os nomes das colunas** para `snake_case` sem
acento (ex.: `"Descr. Serviço"` → `descr_servico`). Testa vários encodings
(`utf-8`, `latin-1`) automaticamente. Remove colunas e linhas totalmente vazias.

### `cleaning.py`
**Converte os tipos** dos dados:
- Números no padrão brasileiro: `"1.234,56"` → `1234.56`.
- Datas `dd/mm/aaaa` (com ou sem hora) → `datetime`.
A escolha de qual coluna é número ou data é feita por **heurística de nome**
(colunas com "valor", "qtd", "total" viram número; com "data", "emissao",
"retorno" viram data), com exceções para códigos (ex.: `numero`, `produto`).

### `datasets.py`
Constrói as **tabelas analíticas** e cria atributos derivados:
- `lead_time_dias` (cliente): `data_devolucao − data_chegada`.
- `lead_time_retorno_dias` (oficina): `data_retorno − data_envio`.
- `atraso_dias` e `dentro_do_prazo` (SLA): comparação com `prev_retorno`.
- `ano`, `mes`, `competencia` (AAAA-MM) para análise temporal.
- `em_garantia` (flag quando o valor é zero).

### `analysis.py`
Implementa as **10 perguntas de negócio**. Cada função recebe o dicionário de
tabelas e devolve um `DataFrame` pronto para gráfico/relatório. A função
`responder_tudo()` roda todas e devolve também os **KPIs** gerais.

### `viz.py`
Gera os **gráficos** (matplotlib/seaborn) e salva em `reports/figures/`:
séries temporais, barras de ranking e pizza de garantia × pago.

---

## 4. Fluxo de execução (pipeline)

`scripts/run_pipeline.py` é o **ponto de entrada**. Ele encadeia:

```
1. datasets.carregar_e_construir()   # lê → limpa → enriquece
2. analysis.responder_tudo()         # roda as 10 perguntas + KPIs
3. viz.gerar_todos()                 # gera as figuras .png
4. salvar_processados()              # grava CSVs limpos em data/processed/
5. gerar_relatorio.montar_relatorio()# monta o .docx final
```

Saídas: `data/processed/*.csv`, `reports/figures/*.png` e
`reports/relatorio_assistencia_tecnica.docx`.

---

## 5. As 10 perguntas de negócio

1. **Volume e sazonalidade** — evolução mensal das assistências.
2. **Motivos de entrada** — principais defeitos (qualidade).
3. **Serviços executados e custo** — o que é feito e quanto custa nas oficinas.
4. **Clientes que mais geram assistência** — recorrência por lojista.
5. **Oficinas** — volume, custo e cumprimento de prazo.
6. **Lead time e SLA** — tempo de conserto e atrasos.
7. **Garantia × Pago** — mix e custo absorvido.
8. **Produtos com mais defeito** — SKUs mais problemáticos.
9. **Custo (oficinas) × Receita (cliente)** — resultado financeiro.
10. **Status / funil** — situação das ordens.

---

## 6. Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python scripts/run_pipeline.py  # gera processados + figuras + relatório
streamlit run app/streamlit_app.py   # (opcional) painel interativo
```

---

## 7. Decisões e limitações

- **Bases limpas vs. relatórios**: usamos apenas as bases transacionais. Os
  arquivos `relacao_*` são exports formatados (encoding latin-1 quebrado,
  cabeçalho no meio do arquivo) e foram descartados.
- **Dois recortes de cliente**: `assistencias_tecnicas_cliente.csv` traz as OS
  recentes (mar–mai/2026); `base_item_assistencia.csv` é a base histórica
  item a item (a mais rica). Por isso algumas análises cobrem períodos
  diferentes — sempre indicado no relatório.
- **Valores zerados**: no fluxo de cliente muitos serviços têm valor 0 (peça em
  garantia). O custo "real" do conserto aparece melhor no lado fornecedor.
- **Privacidade**: as bases contêm nomes de clientes/fornecedores. O
  `.gitignore` bloqueia os CSVs — não suba dados reais ao GitHub.

---

## 8. Próximos passos

- Validar números após a primeira execução.
- Enriquecer o painel Streamlit com filtros (período, cliente, oficina).
- Análise de causa raiz dos motivos de defeito mais caros.
- Publicar o painel (Streamlit Community Cloud).
