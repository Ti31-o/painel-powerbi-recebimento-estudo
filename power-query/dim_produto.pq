// Consulta: dim_produto
// Transformar dados > Nova fonte > Consulta em branco > Editor Avançado > colar.
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\dim_produto.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"id_sku", type text},
        {"produto", type text},
        {"categoria", type text},
        {"caixas_por_pallet", Int64.Type}
    }, "en-US"),
    Limpo = Table.TransformColumns(Tipos, {
        {"id_sku", Text.Trim, type text}, {"produto", Text.Trim, type text}, {"categoria", Text.Trim, type text}
    })
in
    Limpo
