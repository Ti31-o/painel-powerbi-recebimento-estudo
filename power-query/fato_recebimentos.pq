// Consulta: fato_recebimentos
// Transformar dados > Nova fonte > Consulta em branco > Editor Avançado > colar.
// Tabela fato: 1 linha por SKU dentro de uma visita de recebimento.
// SKUs diferentes na mesma visita ficam em linhas separadas, contagem por produto.
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\fato_recebimentos.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"id_linha", Int64.Type},
        {"id_visita", type text},
        {"data_prevista", type date},
        {"data_recebimento", type date},
        {"id_fornecedor", type text},
        {"id_sku", type text},
        {"id_transportadora", type text},
        {"id_centro", type text},
        {"pallets_esperados", Int64.Type},
        {"pallets_recebidos", Int64.Type},
        {"caixas_esperadas", Int64.Type},
        {"caixas_recebidas", Int64.Type},
        {"custo_frete_brl", type number},
        {"tempo_conferencia_min", Int64.Type},
        {"status_conferencia", type text}
    }, "en-US"),
    // Limpeza: remove espaços das chaves de texto e linhas sem visita
    Limpo = Table.TransformColumns(Tipos, {
        {"id_visita", Text.Trim, type text},
        {"id_fornecedor", Text.Trim, type text},
        {"id_sku", Text.Trim, type text}
    }),
    SemVazias = Table.SelectRows(Limpo, each [id_visita] <> null and [id_visita] <> ""),
    // Coluna de apoio para conferência visual (a divergência oficial é medida DAX)
    ComDivergencia = Table.AddColumn(SemVazias, "divergencia_pallets",
        each [pallets_recebidos] - [pallets_esperados], Int64.Type)
in
    ComDivergencia
