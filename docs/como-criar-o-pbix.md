# Como criar o .pbix no Power BI Desktop (grátis, ~15 minutos)

Pré-requisito: **Power BI Desktop** instalado num Windows (download gratuito
na Microsoft Store ou em powerbi.microsoft.com). Não precisa de conta paga
nem publicar no serviço para montar e salvar o arquivo `.pbix` local.

## Passo a passo

1. **Baixe esta pasta** para o computador e anote o caminho da subpasta
   `dados` (ex.: `C:\Users\SeuNome\painel-powerbi-recebimento-estudo\dados`).
2. Abra o Power BI Desktop → **Transformar dados** (abre o Power Query).
3. **Página Inicial > Gerenciar Parâmetros > Novo parâmetro**:
   nome `PastaDados`, tipo Texto, valor = caminho da pasta `dados` do passo 1.
   (O conteúdo está em `power-query/00-parametro-PastaDados.pq`.)
4. Para cada arquivo em `power-query/` (fato + 5 dimensões):
   **Nova fonte > Consulta em branco**, abra o **Editor Avançado**, apague o
   conteúdo, cole o script `.pq` e renomeie a consulta para o nome da tabela
   (`fato_recebimentos`, `dim_data`, `dim_fornecedor`, `dim_produto`,
   `dim_transportadora`, `dim_centro`).
5. **Fechar e aplicar**. Confira as contagens: fato 977 linhas, dim_data 181,
   fornecedor 12, produto 40, transportadora 6, centro 3.
6. Na exibição **Modelo**, crie os relacionamentos de
   `docs/modelo-estrela.md` (arrastar a chave da dimensão para a fato).
   O relacionamento `dim_data → data_prevista` fica inativo — é esperado.
7. **Modelagem > Marcar como tabela de datas** em `dim_data`, coluna `data`.
   Em `dim_data`, classifique `nome_mes` por `mes`
   (Ferramentas de coluna > Classificar por coluna).
8. Crie a tabela de medidas: **Modelagem > Nova tabela** com
   `_Medidas = {1}` e apague a coluna que vier. Depois, para cada medida de
   `dax/medidas.dax`: **Modelagem > Nova medida**, cole o texto e ajuste o
   formato indicado no comentário (%, moeda, casas decimais).
9. Monte as 3 páginas seguindo `docs/paginas-dashboard.md`
   (cartões primeiro, depois os gráficos; segmentações sincronizadas).
10. **Conferência**: sem nenhum filtro, os cartões têm que mostrar
    320 visitas, 977 linhas, 6.230 pallets recebidos, divergência 2,95%,
    69,40% no prazo e R$ 114,13 por pallet
    (valores completos em `dados/kpis-esperados.json`).
    Se algum cartão divergir, o erro está em relacionamento ou medida —
    não nos dados, que são validados por `tests/test_kpis.py`.
11. **Arquivo > Salvar como** `painel-recebimento-estudo.pbix` nesta pasta.
12. Tire prints das 3 páginas e salve em `imagens/`
    (`pagina1-visao-geral.png`, `pagina2-divergencias.png`,
    `pagina3-prazos-custos.png`) para usar no GitHub/LinkedIn depois.

## Alternativa sem Power Query

Se preferir, **Obter dados > Excel** em
`dados/painel-recebimento-dados.xlsx` e marque as 6 abas. Funciona igual,
mas perde o aprendizado do Power Query — que é metade do objetivo do estudo.

## Problemas comuns

- **"Não foi possível encontrar o arquivo"**: o parâmetro `PastaDados`
  aponta para outro caminho. Corrija em Gerenciar Parâmetros.
- **Data virando texto / mês fora de ordem**: confira os tipos no Power Query
  e a classificação de `nome_mes` por `mes` (passo 7).
- **Medida de mês anterior em branco**: `dim_data` não foi marcada como
  tabela de datas, ou o relacionamento ativo está em `data_prevista`
  em vez de `data_recebimento`.
- **Percentual mostrando 0,03 em vez de 2,95%**: a medida está certa,
  falta só o formato percentual no cartão/medida.
