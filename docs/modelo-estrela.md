# Modelo estrela — Painel de Recebimento (estudo)

Grão da tabela fato: **1 linha = 1 SKU dentro de 1 visita de recebimento**.
SKUs diferentes chegando na mesma visita ficam em linhas separadas, com
contagem própria por produto — igual à conferência real de recebimento.

```
                    dim_data (181 dias)
                         │ data
                         │ 1
                         ▼ *
dim_fornecedor 1 ──* fato_recebimentos *── 1 dim_produto
   (12)                 (977 linhas)          (40 SKUs)
                         *        *
                         │        │
              dim_transportadora  dim_centro
                    (6)              (3)
```

## Tabelas

| Tabela | Linhas | Chave | Conteúdo |
|---|---:|---|---|
| `fato_recebimentos` | 977 | `id_linha` | visitas, datas prevista/recebimento, pallets e caixas esperados × recebidos, custo de frete rateado por linha, tempo de conferência, status |
| `dim_data` | 181 | `data` | ano, mês, nome do mês, ano_mes, trimestre, dia da semana, fim de semana (01/01/2026–30/06/2026) |
| `dim_fornecedor` | 12 | `id_fornecedor` | fornecedor fictício + segmento |
| `dim_produto` | 40 | `id_sku` | produto fictício, categoria, caixas por pallet |
| `dim_transportadora` | 6 | `id_transportadora` | transportadora fictícia |
| `dim_centro` | 3 | `id_centro` | centro de distribuição fictício + UF |

## Relacionamentos (todos 1 → *, filtro único, dimensão → fato)

| De | Para | Ativo? |
|---|---|---|
| `dim_data[data]` | `fato_recebimentos[data_recebimento]` | **Sim** — eixo principal de tempo |
| `dim_data[data]` | `fato_recebimentos[data_prevista]` | Não (inativo; usar `USERELATIONSHIP` se precisar analisar pela data prevista) |
| `dim_fornecedor[id_fornecedor]` | `fato_recebimentos[id_fornecedor]` | Sim |
| `dim_produto[id_sku]` | `fato_recebimentos[id_sku]` | Sim |
| `dim_transportadora[id_transportadora]` | `fato_recebimentos[id_transportadora]` | Sim |
| `dim_centro[id_centro]` | `fato_recebimentos[id_centro]` | Sim |

Regras do modelo:

- Marcar `dim_data` como **tabela de datas** (coluna `data`) para as medidas
  de inteligência de tempo (`DATEADD`, `DATESINPERIOD`) funcionarem.
- Ocultar as colunas de chave (`id_*`) na fato na exibição de relatório;
  quem filtra é sempre a dimensão.
- Medidas ficam numa tabela `_Medidas` separada, não espalhadas na fato.
- `status_conferencia` na fato é só conferência visual; os KPIs oficiais
  são medidas DAX calculadas dos números, não contagem do status.
- Custo de frete é **rateado por linha de SKU** (fictício). Somar por visita
  dá o custo da visita; não é custo por nota fiscal real.
