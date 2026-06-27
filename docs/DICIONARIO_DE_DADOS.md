# Dicionário de Dados

Descrição das tabelas e colunas usadas no projeto. Os nomes de coluna são
mostrados já **normalizados** (`snake_case` sem acento, como ficam no código),
com o nome original entre parênteses quando relevante. Tipos: `texto`,
`número`, `data`.

> Os arquivos `relacao_*` **não** estão aqui — são relatórios formatados e não
> entram na análise.

---

## 1. `cliente_os` — `assistencias_tecnicas_cliente.csv`
Ordens de assistência abertas a partir da peça que o **lojista** devolve.
Recorte recente (mar–mai/2026).

| Coluna | Tipo | Descrição |
|---|---|---|
| `numero` | texto | Número da OS de assistência do cliente. |
| `emissao` | data | Data/hora de abertura da OS. |
| `cliente` | texto | Código do cliente (lojista). |
| `nome` | texto | Nome do cliente. |
| `vendedor` / `n_vendedor` | texto | Código e nome do vendedor responsável. |
| `prev_devolucao` | data | Previsão de devolução da peça ao cliente. |
| `cod_interno` | texto | Código interno de referência. |
| `total_servicos` | número | Valor total de serviços. |
| `total_produtos` | número | Valor total de produtos. |
| `valor_total` | número | Valor total da OS. |
| `operacao_padrao` | texto | Tipo de operação: "Em Garantia", "Pré Cadastro", etc. |
| `motivo_padrao` | texto | Motivo da assistência (ex.: CAIU PEDRA, CONSERTO). |
| `status_assist_forne` | texto | Situação (ex.: Aberta). |
| `qtd_total` | número | Quantidade total de itens. |
| `data_envio` | data | Data de envio à oficina. |
| `data_retorno` | data | Data de retorno da oficina. |
| `data_cancelada` / `motivo_cancelada` | data / texto | Cancelamento, se houver. |
| `data_encerramento` | data | Encerramento da OS. |
| `observacoes` | texto | Observações livres. |

---

## 2. `cliente_itens` — `base_item_assistencia.csv`
**Base histórica** item a item / serviço a serviço das assistências de cliente.
É a tabela mais rica do projeto.

| Coluna | Tipo | Descrição |
|---|---|---|
| `cod_assistencia` | texto | Número da assistência (agrupa os itens). |
| `item` | texto | Número do item dentro da assistência. |
| `sequencia` | texto | Sequência do serviço no item. |
| `servico` | texto | Código do serviço executado. |
| `descr_servico` | texto | Descrição do serviço (ex.: CRAVAÇÃO UNITÁRIA, BANHO RÓDIO). |
| `qtd_servico` | número | Quantidade do serviço. |
| `valor_un` | número | Valor unitário do serviço. |
| `valor_total` | número | Valor total do serviço (0 = geralmente garantia). |
| `nr_externo` | texto | Número externo de referência. |
| `status_alinare` | texto | Código de situação interno. |
| `cliente` / `nome_cliente` | texto | Código e nome do lojista. |
| `produto` | texto | Código do produto (SKU). |
| `descr_produto` | texto | Descrição do produto (anel, brinco, colar...). |
| `data_emissao` | data | Emissão da assistência. |
| `data_chegada` | data | Chegada da peça. |
| `data_devolucao` | data | Devolução da peça consertada. |
| **`lead_time_dias`** | número | *(derivado)* `data_devolucao − data_chegada`. |
| **`em_garantia`** | texto/bool | *(derivado)* verdadeiro quando `valor_total = 0`. |
| **`competencia`** | texto | *(derivado)* mês de referência (AAAA-MM). |

---

## 3. `fornecedor_os` — `assistencias_tecnicas_fornecedor.csv`
Ordens de envio de peças às **oficinas/fornecedores** para conserto.

| Coluna | Tipo | Descrição |
|---|---|---|
| `numero` | texto | Número da OS de fornecedor. |
| `data` / `emissao` | data | Data e data/hora de emissão. |
| `fornecedor` | texto | Código do fornecedor (oficina). |
| `nome_fornecedor` | texto | Nome da oficina (ex.: LUMIN, DELTA FOLHEACAO). |
| `assist_cliente` | texto | Vínculo com a assistência de cliente de origem. |
| `tipo_pgto` | texto | Forma de pagamento (ex.: A COMBINAR). |
| `valor_merc` | número | Valor da mercadoria. |
| `valor_total` | número | Valor total enviado. |
| `total_servicos` | número | Valor total de serviços. |
| `qtd_total` | número | Quantidade de itens. |
| `prev_retorno` | data | Previsão de retorno da oficina (base do SLA). |
| `data_envio` | data | Data de envio. |
| `data_retorno` | data | Data efetiva de retorno. |
| `operacao_padrao` | texto | Em Garantia / pago. |
| `motivo_padrao` | texto | Motivo (ex.: DESCASCOU BANHO, CAIU PEDRA). |
| `data_encerramento` | data | Encerramento da OS. |
| **`lead_time_retorno_dias`** | número | *(derivado)* `data_retorno − data_envio`. |
| **`atraso_dias`** | número | *(derivado)* `data_retorno − prev_retorno`. |
| **`dentro_do_prazo`** | bool | *(derivado)* atraso ≤ 0. |

---

## 4. `fornecedor_itens` — `itens_assistencia_tecnica_fornecedor.csv`
Itens (peças) enviados a cada oficina, com vínculo de volta ao cliente.

| Coluna | Tipo | Descrição |
|---|---|---|
| `assistencia` | texto | Número da OS de fornecedor. |
| `emissao` | data | Emissão. |
| `fornecedor` / `nome_fornecedor` | texto | Oficina. |
| `prev_retorno` | data | Previsão de retorno. |
| `item` | texto | Número do item. |
| `produto` | texto | Código do produto. |
| `descricao` | texto | Descrição da peça. |
| `quantidade` | número | Quantidade. |
| `valor_unitario` / `valor_total` | número | Valor da peça. |
| `valor_servico` | número | Valor do serviço associado. |
| `operacao` | texto | Em Garantia / pago. |
| `motivo_principal` | texto | Motivo do conserto. |
| `qtd_retornado` / `qtd_cancelada` | número | Controle de retorno. |
| `situacao` | texto | Situação (Retornado, Pendente...). |
| `assist_cliente` | texto | Assistência de cliente de origem. |
| `item_assist_cliente` | texto | Item correspondente no cliente. |
| `cliente` | texto | Código do lojista de origem. |

---

## 5. `fornecedor_servicos` — `servico_assistencia_tecnica_fornecedor.csv`
**Serviços** executados pelas oficinas (onde está o custo real do conserto).

| Coluna | Tipo | Descrição |
|---|---|---|
| `assistencia` | texto | Número da OS de fornecedor. |
| `emissao` | data | Emissão. |
| `fornecedor` / `nome_fornecedor` | texto | Oficina. |
| `produto` / `descr_produto` | texto | Peça em conserto. |
| `servico` | texto | Código do serviço. |
| `descr_servico` | texto | Descrição (ARRUMAR FECHO, SOLDA, BANHO RÓDIO...). |
| `quantidade` | número | Quantidade. |
| `peso_total_g` | número | Peso total em gramas (relevante para banho). |
| `valor_unitario` / `valor_total` | número | Custo do serviço. |
| `operacao` | texto | Em Garantia / pago. |
| `situacao` | texto | Situação (Pendente, Efetivado...). |
| `data` | data | Data do serviço. |

---

## 6. `retorno_os` — `retornos_assistencia_fornecedor.csv`
Cabeçalho dos **retornos** das oficinas.

| Coluna | Tipo | Descrição |
|---|---|---|
| `codigo` | texto | Número do retorno. |
| `data` / `data_hora` | data | Data do retorno. |
| `fornecedor` / `nome_fornecedor` | texto | Oficina. |
| `qtd_total` | número | Quantidade retornada. |
| `valor_total` | número | Valor total do retorno. |

---

## 7. `retorno_itens` — `itens_retornado_assistencia_fornecedor.csv`
Itens efetivamente **retornados** das oficinas.

| Coluna | Tipo | Descrição |
|---|---|---|
| `assistencia` | texto | OS de fornecedor de origem. |
| `item_assist` / `item_ret` | texto | Item da assistência / do retorno. |
| `retorno` | texto | Número do retorno. |
| `produto` / `descricao` | texto | Peça retornada. |
| `quantidade` | número | Quantidade. |
| `valor_unitario` / `valor_total` | número | Valor da peça. |
| `valor_total_servico` | número | Valor do serviço. |
| `qtd_item` / `qtd_ja_retornado` / `qtd_saldo` | número | Controle de saldo. |
| `operacao` | texto | Em Garantia / pago. |
| `situacao` | texto | Situação (Efetivado, Pendente...). |
| `data_entrada` | data | Entrada do retorno. |

---

## Relacionamentos principais

```
cliente_itens.cod_assistencia ──┐
                                 ├─ (mesma assistência)
cliente_os.numero ──────────────┘

fornecedor_os.numero ── fornecedor_itens.assistencia ── fornecedor_servicos.assistencia
        │
        └─ assist_cliente ──► cliente_os.numero   (liga o envio à oficina ao pedido do lojista)

fornecedor_os.numero ── retorno_itens.assistencia   (o que voltou de cada envio)
```
