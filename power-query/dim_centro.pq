// Consulta: dim_centro
// Transformar dados > Nova fonte > Consulta em branco > Editor Avançado > colar.
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\dim_centro.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"id_centro", type text},
        {"centro", type text},
        {"uf", type text}
    }, "en-US"),
    Limpo = Table.TransformColumns(Tipos, {
        {"id_centro", Text.Trim, type text}, {"centro", Text.Trim, type text}, {"uf", Text.Trim, type text}
    })
in
    Limpo
