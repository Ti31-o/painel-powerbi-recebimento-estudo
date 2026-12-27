# Especificação das páginas do dashboard

Canvas 16:9 (1280×720). Tema claro, uma cor de destaque (azul) + cinzas;
vermelho só para divergência/atraso. Título em toda página:
"Painel de Recebimento — projeto de estudo, dados fictícios".

Filtros (segmentações) presentes nas 3 páginas, sincronizados
(Exibição > Sincronizar segmentações): `dim_data[ano_mes]`,
`dim_centro[centro]`, `dim_fornecedor[segmento]`, `dim_produto[categoria]`.

## Página 1 — Visão geral

Linha de cartões (sem filtro, devem bater com `dados/kpis-esperados.json`):

| Cartão | Medida DAX | Valor esperado sem filtro |
|---|---|---:|
| Visitas | `[Total Visitas]` | 320 |
| Linhas de SKU | `[Total Linhas SKU]` | 977 |
| Pallets recebidos | `[Pallets Recebidos]` | 6.230 |
| Taxa de divergência | `[Taxa Divergência Pallets %]` | 2,95% |
| No prazo | `[% No Prazo]` | 69,40% |
| Custo por pallet | `[Custo por Pallet Recebido]` | R$ 114,13 |

Visuais:

1. **Colunas + linha** — eixo `dim_data[ano_mes]`; colunas
   `[Pallets Esperados]` × `[Pallets Recebidos]`; linha
   `[Taxa Divergência Pallets %]` no eixo secundário.
2. **Linha** — `[% No Prazo]` por `ano_mes`, com linha de meta em 80%
   (painel Analítico > Linha constante).
3. **Barras horizontais** — `[Pallets Recebidos]` por `dim_centro[centro]`.
4. **Rosca** — `[Total Linhas SKU]` por `status_conferencia`
   (Conforme × Divergente).

## Página 2 — Divergências e fornecedores

Cartões: `[Linhas Divergentes]` (137), `[% Linhas Divergentes]` (14,02%),
`[Pallets Divergentes (abs)]` (187), `[Divergência Pallets (líquida)]` (−101).
A diferença entre divergência absoluta e líquida é o ponto de estudo:
faltas e sobras se cancelam na líquida e escondem o problema.

Visuais:

1. **Tabela de fornecedores** — `dim_fornecedor[fornecedor]`,
   `[Total Linhas SKU]`, `[Taxa Divergência Pallets %]`, `[% No Prazo]`,
   `[Rank Fornecedor Divergência]`; formatação condicional (escala de cor)
   na taxa de divergência; ordenar pela taxa, decrescente.
2. **Barras** — Top 10 SKUs por `[Pallets Divergentes (abs)]`
   (filtro de visual: Top N = 10 por essa medida), eixo `dim_produto[id_sku]`.
3. **Barras empilhadas** — linhas Conforme × Divergente por
   `dim_produto[categoria]`.
4. **Dispersão** — X `[% No Prazo]`, Y `[Taxa Divergência Pallets %]`,
   detalhe `dim_fornecedor[fornecedor]`, tamanho `[Total Linhas SKU]`.
   Fornecedor bom fica no canto inferior direito.

## Página 3 — Prazos e custos

Cartões: `[Atraso Médio (dias)]` (0,48), `[Tempo Médio Conferência (min)]`
(36,0), `[Custo Frete Total]` (R$ 711.016,80), `[Variação Pallets MoM %]`
(depende do mês filtrado).

Visuais:

1. **Colunas** — `[Custo Frete Total]` por `ano_mes` + linha
   `[Custo por Pallet Recebido]`.
2. **Barras** — `[% No Prazo]` por `dim_transportadora[transportadora]`,
   ordenado decrescente, meta 80% como linha constante.
3. **Matriz** — linhas `dim_centro[centro]`, colunas `dim_data[trimestre]`,
   valores `[Pallets Recebidos]` e `[% No Prazo]`.
4. **Linha** — `[Taxa Divergência Média 3M %]` por `ano_mes`
   (média móvel; mostra tendência sem o ruído do mês).

## Acessibilidade e acabamento

- Não depender só de cor: rótulos de dados nos cartões e nas barras principais.
- Texto alternativo em cada visual (Formatar > Geral > Texto alternativo).
- Ordem de tabulação seguindo a leitura: filtros → cartões → gráficos.
- Tooltip de página opcional: reaproveitar a Página 2 como dica ao passar
  o mouse sobre um fornecedor.
