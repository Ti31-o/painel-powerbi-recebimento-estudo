// Consulta: dim_transportadora
// Transformar dados > Nova fonte > Consulta em branco > Editor Avançado > colar.
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\dim_transportadora.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"id_transportadora", type text},
        {"transportadora", type text}
    }, "en-US"),
    Limpo = Table.TransformColumns(Tipos, {
        {"id_transportadora", Text.Trim, type text}, {"transportadora", Text.Trim, type text}
    })
in
    Limpo
