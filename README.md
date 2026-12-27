# Painel de Recebimento em Power BI — projeto de estudo

Dashboard de indicadores de recebimento/logística modelado para Power BI:
modelo estrela, Power Query (M), medidas DAX e especificação de 3 páginas.
O tema vem da minha rotina de conferência de mercadorias por SKU — SKUs
diferentes na mesma visita são contados separadamente, por produto.

> **Projeto de estudo, com dados 100% fictícios.** Fornecedores,
> transportadoras, centros e valores foram inventados e gerados por script
> (`src/gerar_dados.py`, seed fixa). Não é experiência profissional com
> Power BI nem dado de empresa real.

## O que tem aqui — e o que não tem

Tem:

- Dataset fictício em CSV + Excel: fato de **977 linhas** (320 visitas,
  jan–jun/2026) e 5 dimensões — `dados/`
- Modelo estrela documentado, com relacionamentos e grão da fato —
  `docs/modelo-estrela.md`
- Scripts **Power Query (M)** prontos para colar, com parâmetro de pasta —
  `power-query/`
- **21 medidas DAX** comentadas (divergência absoluta × líquida, % no prazo,
  custo por pallet, inteligência de tempo, ranking, média móvel) —
  `dax/medidas.dax`
- Especificação das 3 páginas do dashboard (cartões, visuais, filtros,
  formatação condicional, acessibilidade) — `docs/paginas-dashboard.md`
- KPIs esperados sem filtro + testes em Python que validam as mesmas
  regras das medidas DAX — `dados/kpis-esperados.json`, `tests/`

**Não tem (ainda): arquivo `.pbix` nem prints do dashboard.**
Este projeto foi montado num ambiente Linux, onde o Power BI Desktop não
roda. O `.pbix` é criado seguindo `docs/como-criar-o-pbix.md`
(Power BI Desktop gratuito no Windows, ~15 minutos colando os scripts
deste repositório) e os prints vão para `imagens/` depois disso.
Até lá, a afirmação honesta é: *"modelei o painel (dados, Power Query,
DAX e layout) em projeto de estudo; a montagem no Power BI Desktop é o
passo seguinte"* — não "dashboard Power BI publicado".

## KPIs do dataset fictício (sem filtro)

| Indicador | Valor |
|---|---:|
| Visitas de recebimento | 320 |
| Linhas de SKU conferidas | 977 |
| Pallets esperados → recebidos | 6.331 → 6.230 |
| Divergência líquida de pallets | −101 |
| Pallets divergentes (absoluto, linha a linha) | 187 |
| Taxa de divergência de pallets | 2,95% |
| Linhas divergentes (pallets ou caixas) | 137 (14,02%) |
| Recebimentos no prazo | 69,40% |
| Atraso médio | 0,48 dia |
| Tempo médio de conferência | 36,0 min/linha |
| Custo de frete total (rateado, fictício) | R$ 711.016,80 |
| Custo por pallet recebido | R$ 114,13 |

Leitura de estudo: a divergência **líquida** (−101) parece menor que o
problema real — faltas e sobras se cancelam. A medida **absoluta** (187
pallets, 2,95%) é a que mostra o tamanho da divergência de conferência.
É a mesma lógica de não olhar um indicador sozinho.

## Como reproduzir

```bash
python3 src/gerar_dados.py          # regenera CSVs, xlsx e kpis-esperados.json
python3 -m unittest discover -s tests -v   # 13 testes, só biblioteca padrão
python3 src/kpis.py                 # imprime os KPIs calculados em Python
```

Depois, montar o `.pbix`: `docs/como-criar-o-pbix.md`.

## Estrutura

```
dados/         CSVs do modelo estrela, xlsx com 6 abas, kpis-esperados.json
power-query/   parâmetro PastaDados + 1 script M por tabela
dax/           medidas.dax (21 medidas comentadas)
docs/          modelo-estrela.md, paginas-dashboard.md, como-criar-o-pbix.md
src/           gerar_dados.py (dataset fictício), kpis.py (KPIs = DAX em Python)
tests/         test_kpis.py (13 testes unittest)
imagens/       placeholder — prints só depois de montar o .pbix
```

## Limites honestos

- Dados fictícios gerados por script; nenhum número aqui é de operação real.
- Custo de frete é rateado por linha de SKU de forma inventada, só para
  exercitar medida de custo por pallet.
- Sem `.pbix` e sem prints até a montagem no Power BI Desktop (Windows).
- Power BI Fabric, publicação no serviço, RLS e atualização agendada
  **não** fazem parte deste estudo.
