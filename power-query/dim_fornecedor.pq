// Consulta: dim_fornecedor
// Transformar dados > Nova fonte > Consulta em branco > Editor Avançado > colar.
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\dim_fornecedor.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"id_fornecedor", type text},
        {"fornecedor", type text},
        {"segmento", type text}
    }, "en-US"),
    Limpo = Table.TransformColumns(Tipos, {
        {"id_fornecedor", Text.Trim, type text}, {"fornecedor", Text.Trim, type text}, {"segmento", Text.Trim, type text}
    })
in
    Limpo
